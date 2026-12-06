import hashlib, hmac, os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).with_name('.env'))

# Merchant details for dynamic UPI intents. Override these in backend/.env.
UPI_ID = os.getenv('UPI_ID', 'arunpgeorgekutty@oksbi')
PAYEE_NAME = os.getenv('UPI_PAYEE_NAME', 'Arun P. Georgekutty')

def configured(name, placeholder):
    value = os.getenv(name, '')
    return bool(value and value != placeholder and not value.endswith('replace'))
def create_gateway_order(amount_inr: int, gateway: str):
    if gateway == 'upi_qr':
        return {'mode': 'upi_qr', 'id': f'upi_{os.urandom(8).hex()}'}
    if gateway == 'razorpay' and configured('RAZORPAY_KEY_ID', 'rzp_test_replace') and configured('RAZORPAY_KEY_SECRET', 'replace'):
        import razorpay
        client = razorpay.Client(auth=(os.environ['RAZORPAY_KEY_ID'], os.environ['RAZORPAY_KEY_SECRET']))
        return {'mode':'razorpay','id':client.order.create({'amount': amount_inr * 100, 'currency':'INR', 'receipt':'atelier'})['id'], 'key_id':os.environ['RAZORPAY_KEY_ID']}
    return {'mode':'sandbox','id':f'sandbox_{amount_inr}_{os.urandom(4).hex()}', 'client_secret':None}
def verify_razorpay_signature(order_id, payment_id, signature):
    secret = os.getenv('RAZORPAY_KEY_SECRET', '')
    expected = hmac.new(secret.encode(), f'{order_id}|{payment_id}'.encode(), hashlib.sha256).hexdigest()
    return bool(signature) and hmac.compare_digest(expected, signature)

