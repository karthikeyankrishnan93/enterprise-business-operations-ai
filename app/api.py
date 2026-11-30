import logging
from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from app.agent import create_agent
from app.approval import ApprovalManager
from app.audit import get_run_steps, update_pending_step

logger = logging.getLogger(__name__)

app = FastAPI(
    title="EnterpriseOps AI",
    description="Enterprise Business Operations AI Agent API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = create_agent()
approval_manager = ApprovalManager(agent.registry)

class RunRequest(BaseModel):
    goal: str = Field(..., min_length=1, max_length=2000)
    user_id: str = Field(
        default="default_user",
        min_length=1,
        max_length=100,
    )

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "EnterpriseOps AI",
        "version": "1.0.0",
    }

@app.post("/run")
def run_agent(request: RunRequest):
    try:
        result = agent.run(
            request.goal,
            user_id=request.user_id,
        )

        response = jsonable_encoder(result)

        if str(result.status).upper() == "LIMIT_REACHED":
            raise HTTPException(
                status_code=429,
                detail="Hourly run limit exceeded. Please try again later.",
            )

        if str(result.status).upper() == "FAILED":
            error_text = str(result.answer).lower()

            if "hourly" in error_text or "rate limit" in error_text:
                raise HTTPException(
                    status_code=429,
                    detail="Hourly run limit exceeded.",
                )

        return response

    except HTTPException:
        raise

    except Exception:
        logger.exception("Agent execution failed.")

        raise HTTPException(
            status_code=500,
            detail="Agent execution failed. Check application logs.",
        )

@app.get("/pending-actions")
def get_pending_actions():
    try:
        actions = approval_manager.list_pending_actions()

        return {
            "count": len(actions),
            "pending_actions": jsonable_encoder(actions),
        }

    except Exception:
        logger.exception("Unable to retrieve pending actions.")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve pending actions.",
        )

@app.post("/approve/{action_id}")
def approve_action(action_id: int):
    try:
        approval_result = approval_manager.review_action(
            action_id,
            approved=True,
        )

        execution_result = approval_manager.execute_approved_action(
            action_id
        )

        update_pending_step(
            run_id=approval_result["run_id"],
            status="SUCCESS",
            observation=(
                "Human approved the action. "
                f"Execution completed successfully: {execution_result}"
            ),
        )

        return {
            "message": "Action approved and executed successfully.",
            "approval": jsonable_encoder(approval_result),
            "execution": jsonable_encoder(execution_result),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception:
        logger.exception("Approval execution failed.")

        raise HTTPException(
            status_code=500,
            detail="Approval execution failed.",
        )

@app.post("/reject/{action_id}")
def reject_action(action_id: int):
    try:
        result = approval_manager.review_action(
            action_id,
            approved=False,
        )

        update_pending_step(
            run_id=result["run_id"],
            status="REJECTED",
            observation="Human rejected the action. Execution was not performed.",
        )

        return {
            "message": "Action rejected successfully.",
            "result": jsonable_encoder(result),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception:
        logger.exception("Action rejection failed.")

        raise HTTPException(
            status_code=500,
            detail="Action rejection failed.",
        )

@app.get("/runs/{run_id}")
def get_run_audit(run_id: str):
    try:
        steps = get_run_steps(run_id)

        if not steps:
            raise HTTPException(
                status_code=404,
                detail="No audit records found for this run.",
            )

        return {
            "run_id": run_id,
            "total_steps": len(steps),
            "audit_trail": jsonable_encoder(steps),
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Unable to retrieve audit trail.")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve audit trail.",
        )

@app.get("/usage")
def get_usage(user_id: str = "default_user"):
    try:
        usage = agent.cost.get_usage(user_id)

        return {
            "user_id": user_id,
            "usage": jsonable_encoder(usage),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception:
        logger.exception("Unable to retrieve usage information.")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve usage information.",
        )