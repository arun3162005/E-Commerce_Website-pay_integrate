import json, os, secrets
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import Base, engine, get_db
from models import User, Product, PromoCode, Order, OrderItem
from schemas import UserCreate, Login, AuthResponse, UserOut, PromoRequest, CheckoutRequest, PaymentVerification
from auth import hash_password, verify_password, create_token, current_user
from payments import create_gateway_order, verify_razorpay_signature, UPI_ID, PAYEE_NAME

app=FastAPI(title='ATELIER // STUDIO API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
ROOT=Path(__file__).resolve().parent.parent; FRONTEND=ROOT/'frontend'; Base.metadata.create_all(engine)
app.mount('/static', StaticFiles(directory=FRONTEND), name='static')
def user_out(u): return UserOut.model_validate(u)
def product_out(p): return {'id':p.id,'slug':p.slug,'name':p.name,'category':p.category,'price_inr':p.price_inr,'hsn_code':p.hsn_code,'stock_qty':p.stock_qty,'rating':p.rating,'reviews_count':p.reviews_count,'variants':p.variants_json,'specs':p.specs_json,'image_url':p.image_url,'description':p.description}
def order_out(o): return {'order_number':o.order_number,'subtotal_inr':o.subtotal_inr,'discount_inr':o.discount_inr,'shipping_inr':o.shipping_inr,'cgst_inr':o.cgst_inr,'sgst_inr':o.sgst_inr,'igst_inr':o.igst_inr,'total_inr':o.total_inr,'promo_code':o.promo_code,'shipping_state':o.shipping_state,'gateway':o.gateway,'gateway_order_id':o.gateway_order_id,'gateway_payment_id':o.gateway_payment_id,'payment_status':o.payment_status,'order_status':o.order_status,'created_at':o.created_at.isoformat(),'items':[{'product_id':i.product_id,'product_name':i.product_name,'hsn_code':i.hsn_code,'variant':i.variant,'unit_price_inr':i.unit_price_inr,'quantity':i.quantity} for i in o.items]}
@app.get('/')
def index(): return FileResponse(FRONTEND/'index.html')
@app.post('/api/auth/register', response_model=AuthResponse)
def register(payload: UserCreate, db: Session=Depends(get_db)):
    if db.query(User).filter_by(email=payload.email).first(): raise HTTPException(409,'Email already registered')
    data=payload.model_dump(); password=data.pop('password'); user=User(password_hash=hash_password(password),**data); db.add(user); db.commit(); db.refresh(user); return {'token':create_token(user.id),'user':user_out(user)}
@app.post('/api/auth/login', response_model=AuthResponse)
def login(payload: Login, db: Session=Depends(get_db)):
    user=db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password,user.password_hash): raise HTTPException(401,'Invalid email or password')
    return {'token':create_token(user.id),'user':user_out(user)}
@app.post('/api/auth/demo-login', response_model=AuthResponse)
def demo_login(db: Session=Depends(get_db)):
    user=db.query(User).filter_by(email='aarav.sharma@atelier.in').first()
    if not user: raise HTTPException(503,'Run seed.py before using demo login')
    return {'token':create_token(user.id),'user':user_out(user)}
@app.get('/api/auth/me', response_model=UserOut)
def me(user=Depends(current_user)): return user_out(user)
@app.get('/api/products')
def products(category: str|None=None, search: str|None=None, sort: str='featured', db: Session=Depends(get_db)):
    q=db.query(Product)
    if category and category!='All': q=q.filter(Product.category==category)
    if search: q=q.filter(or_(Product.name.ilike(f'%{search}%'),Product.description.ilike(f'%{search}%'),Product.category.ilike(f'%{search}%')))
    items=q.all(); key={'price_asc':lambda x:x.price_inr,'price_desc':lambda x:-x.price_inr,'rating':lambda x:-x.rating}.get(sort,lambda x:x.id); return [product_out(x) for x in sorted(items,key=key)]
@app.get('/api/products/{product_id}')
def product(product_id:int,db:Session=Depends(get_db)):
    p=db.get(Product,product_id)
    if not p: raise HTTPException(404,'Product not found')
    return product_out(p)
@app.post('/api/promos/validate')
def validate_promo(payload:PromoRequest,db:Session=Depends(get_db)):
    promo=db.query(PromoCode).filter_by(code=payload.code.upper(),active=True).first()
    if not promo: raise HTTPException(400,'Promo code is invalid or expired')
    return {'code':promo.code,'discount_pct':promo.discount_pct}
@app.post('/api/checkout/create-order')
def create_order(payload:CheckoutRequest,user=Depends(current_user),db:Session=Depends(get_db)):
    products={p.id:p for p in db.query(Product).filter(Product.id.in_([i.product_id for i in payload.items])).with_for_update().all()}
    if not payload.items: raise HTTPException(400,'Your cart is empty')
    if len(products)!=len({i.product_id for i in payload.items}): raise HTTPException(400,'A product is unavailable')
    subtotal=0
    for item in payload.items:
        p=products[item.product_id]
        if item.quantity>p.stock_qty: raise HTTPException(400,f'Only {p.stock_qty} units of {p.name} remain')
        if item.variant not in p.variants_json: raise HTTPException(400,f'Invalid finish for {p.name}')
        subtotal += p.price_inr*item.quantity
    promo=db.query(PromoCode).filter_by(code=(payload.promo_code or '').upper(),active=True).first() if payload.promo_code else None
    discount=(subtotal*promo.discount_pct)//100 if promo else 0; taxable=subtotal-discount; shipping=0 if taxable>=4999 else 199; gst=round(taxable*.18); cgst=round(gst/2) if payload.shipping_state=='Karnataka' else 0; sgst=cgst; igst=gst if payload.shipping_state!='Karnataka' else 0; total=taxable+shipping+gst
    gateway=create_gateway_order(total,payload.gateway); number=f'ORD-IN-{secrets.randbelow(9000)+1000}'; address=json.dumps(payload.shipping_address.model_dump())
    order=Order(order_number=number,user_id=user.id,subtotal_inr=subtotal,discount_inr=discount,shipping_inr=shipping,cgst_inr=cgst,sgst_inr=sgst,igst_inr=igst,total_inr=total,promo_code=promo.code if promo else None,shipping_address_snapshot=address,shipping_state=payload.shipping_state,gateway=payload.gateway,gateway_order_id=gateway['id'])
    db.add(order); db.flush()
    for item in payload.items:
        p=products[item.product_id]; db.add(OrderItem(order_id=order.id,product_id=p.id,product_name=p.name,hsn_code=p.hsn_code,variant=item.variant,unit_price_inr=p.price_inr,quantity=item.quantity))
    db.commit(); db.refresh(order); return {'order':order_out(order),'payment':gateway,'upi':{'upi_id':UPI_ID,'payee_name':PAYEE_NAME},'pricing':{'subtotal_inr':subtotal,'discount_inr':discount,'shipping_inr':shipping,'gst_inr':gst,'total_inr':total}}
@app.post('/api/checkout/verify-payment')
def verify_payment(payload:PaymentVerification,user=Depends(current_user),db:Session=Depends(get_db)):
    order=db.query(Order).filter_by(order_number=payload.order_number,user_id=user.id).first()
    if not order: raise HTTPException(404,'Order not found')
    valid=(order.gateway=='upi_qr' and payload.sandbox_token=='upi_qr_success') or (payload.sandbox_token=='sandbox_success' and order.gateway!='upi_qr') or (order.gateway=='razorpay' and verify_razorpay_signature(payload.razorpay_order_id or order.gateway_order_id,payload.razorpay_payment_id or '',payload.razorpay_signature or ''))
    if not valid: order.payment_status='failed'; db.commit(); raise HTTPException(400,'Payment verification failed')
    if order.payment_status!='paid':
        for item in order.items:
            p=db.get(Product,item.product_id)
            if not p or p.stock_qty<item.quantity: raise HTTPException(409,'Stock changed; payment cannot be fulfilled')
            p.stock_qty-=item.quantity
        order.payment_status='paid'; order.gateway_payment_id=payload.razorpay_payment_id or payload.sandbox_token; order.order_status='PAID (UPI QR)' if order.gateway=='upi_qr' else 'confirmed'; db.commit(); db.refresh(order)
    return order_out(order)
@app.get('/api/orders')
def orders(user=Depends(current_user),db:Session=Depends(get_db)): return [order_out(o) for o in db.query(Order).filter_by(user_id=user.id).order_by(Order.created_at.desc()).all()]
@app.get('/api/orders/{order_number}/invoice')
def invoice(order_number:str,user=Depends(current_user),db:Session=Depends(get_db)):
    o=db.query(Order).filter_by(order_number=order_number,user_id=user.id).first()
    if not o: raise HTTPException(404,'Invoice not found')
    return {'invoice_number':f'INV-{o.order_number}','seller':{'name':'ATELIER // STUDIO','gstin':os.getenv('SELLER_GSTIN','29AABCA8829K1Z5'),'address':'Indiranagar, Bengaluru, Karnataka'},'customer':{'name':user.full_name,'email':user.email,'phone':user.phone,'address':json.loads(o.shipping_address_snapshot)},'order':order_out(o),'tax':{'taxable_amount_inr':o.subtotal_inr-o.discount_inr,'cgst_inr':o.cgst_inr,'sgst_inr':o.sgst_inr,'igst_inr':o.igst_inr,'gst_rate':18}}

