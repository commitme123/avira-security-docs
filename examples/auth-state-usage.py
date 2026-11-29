"""Example: Telephony auth state machine usage."""

from src.shared.auth_state import (
    get_or_create_session_auth,
    elevate_to_l1,
    elevate_to_l2,
    require_tier,
    AuthTier,
    get_otp_manager,
)
from src.shared.banking_models import CustomerRecord


customer = CustomerRecord(
    customer_id="CUST-001",
    full_name="نورة أحمد",
    identity_number="123456789",
    primary_account=None,
    beneficiaries=[],
)


def handle_call(session_id: str):
    # L0: call starts unauthenticated
    session = get_or_create_session_auth(session_id)
    assert session.tier == AuthTier.L0_UNAUTHENTICATED

    # L1: after identity verification
    session = elevate_to_l1(session_id, customer)
    assert session.tier == AuthTier.L1_IDENTIFIED

    # L2: after OTP verification
    otp_manager = get_otp_manager()
    otp_manager.generate_otp(session_id, deterministic_code="7519")
    result = otp_manager.verify_otp(session_id, "سبعة، خمسة، واحد، تسعة")
    assert result.success is True

    session = elevate_to_l2(session_id)
    assert session.tier == AuthTier.L2_OTP_VERIFIED

    # Enforce L2 for sensitive operation
    require_tier(session_id, AuthTier.L2_OTP_VERIFIED, action_name="transfer_funds")
    print("Authorized for fund transfer")


if __name__ == "__main__":
    handle_call("call-001")
