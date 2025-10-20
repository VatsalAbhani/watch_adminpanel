# Mock payment gateway for development
from typing import Dict, Any
import secrets

class PaymentGateway:
    def create_upi_payment(self, amount: float, upi_id: str, order_id: str) -> Dict[str, Any]:
        """Create UPI payment intent"""
        try:
            return {
                "id": f"pay_{secrets.token_hex(10)}",
                "amount": int(amount * 100),
                "currency": "INR",
                "status": "created"
            }
        except Exception as e:
            raise Exception(f"UPI payment creation failed: {str(e)}")

    def verify_payment(self, payment_id: str) -> bool:
        """Verify payment status"""
        return True  # Mock verification

    def process_cod_payment(self, order_id: str) -> Dict[str, Any]:
        """Process Cash on Delivery"""
        return {
            "status": "confirmed",
            "payment_method": "cod",
            "order_id": order_id
        }

payment_gateway = PaymentGateway()