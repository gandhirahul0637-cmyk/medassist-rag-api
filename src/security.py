import logging
from fastapi import HTTPException, Header

# Configure audit logging to write every query to audit.log
logging.basicConfig(
    filename="audit.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

ALLOWED_ROLES = {"claims_processor", "clinical_ops", "admin"}

def verify_role(x_user_role: str = Header(...)):
    """RBAC Check: Verifies that the caller has an authorized healthcare role."""
    if x_user_role not in ALLOWED_ROLES:
        logging.warning(f"UNAUTHORIZED ACCESS ATTEMPT | Role: {x_user_role}")
        raise HTTPException(
            status_code=403,
            detail=f"Access denied: Role '{x_user_role}' is not authorized."
        )
    return x_user_role

def log_query(role: str, query: str):
    """Audit Trail: Logs every authorized query for compliance."""
    logging.info(f"ROLE: {role} | QUERY: {query}")