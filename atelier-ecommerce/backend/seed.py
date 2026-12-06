from database import Base, SessionLocal, engine
from models import User, Product, PromoCode, Order, OrderItem
from auth import hash_password
from datetime import datetime

PRODUCTS = [
('studio-anc-wireless-headphones','Studio ANC Wireless Headphones','Electronics',24999,'8518',['Matte Obsidian','Warm Sand','Brushed Silver'],['40-hour battery','Adaptive ANC','Bluetooth 5.3'],'Deep, detailed sound in a sculptural wireless form.','https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=85'),
('cnc-aluminum-mechanical-keyboard','CNC Aluminum Mechanical Keyboard','Workspace',14499,'8471',['Space Grey','E-White'],['Hot-swappable switches','USB-C wired','Per-key RGB'],'A considered typing instrument machined from solid aluminium.','https://images.unsplash.com/photo-1595225476474-87563907a212?auto=format&fit=crop&w=900&q=85'),
('architectural-brass-task-lamp','Architectural Brass Task Lamp','Workspace',8999,'9405',['Aged Brass','Anodized Black'],['Dimmable LED','Adjustable arm','2700K–5000K'],'Warm architectural light for late-night focus.','https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=900&q=85'),
('ballistic-nylon-commuter-backpack','Ballistic Nylon Commuter Backpack','Apparel',11499,'4202',['Charcoal Black','Olive Drab'],['16-inch laptop sleeve','Water-resistant','22L capacity'],'A daily carry designed for the Bengaluru commute.','https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=900&q=85'),
('pour-over-precision-coffee-kettle','Pour-Over Precision Coffee Kettle','Lifestyle',6499,'8516',['Matte Black','Copper Finish'],['900ml capacity','Gooseneck spout','Temperature gauge'],'Slow mornings, precise pours, better coffee.','https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=900&q=85'),
('magsafe-walnut-brass-charging-stand','MagSafe Walnut & Brass Charging Stand','Electronics',4999,'8504',['American Walnut','Smoked Oak'],['MagSafe compatible','Solid brass base','Desk cable management'],'A quiet landing place for your phone.','https://images.unsplash.com/photo-1586816879360-004f5b0c51e3?auto=format&fit=crop&w=900&q=85'),
('merino-wool-everyday-overshirt','Merino Wool Everyday Overshirt','Apparel',7499,'6205',['Slate Navy','Espresso'],['100% merino wool','Relaxed fit','Mother-of-pearl buttons'],'Naturally breathable layering for every season.','https://images.unsplash.com/photo-1591047139829-d91aecb6caea?auto=format&fit=crop&w=900&q=85'),
('double-walled-titanium-travel-tumbler','Double-Walled Titanium Travel Tumbler','Lifestyle',3499,'9617',['Raw Titanium','Graphite PVD'],['350ml capacity','Leak-resistant lid','12-hour insulation'],'A featherweight ritual companion for the road.','https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=900&q=85')]
PRODUCTS += [
('atelier-pocket-notebook','Atelier Pocket Notebook','Lifestyle',79,'4820',['Natural Kraft'],['A6 format','80 pages','Recycled paper'],'A small notebook for quick ideas and daily lists.','https://images.unsplash.com/photo-1523635050353-f5b60dafa07c?auto=format&fit=crop&w=900&q=85'),
('linen-cable-tie','Linen Cable Tie','Workspace',99,'6307',['Natural Linen','Charcoal'],['Reusable closure','Soft woven linen','Fits desk cables'],'A simple textile detail for a calmer workspace.','https://images.unsplash.com/photo-1649959223405-f927e0fc1e05?auto=format&fit=crop&w=900&q=85'),
('anodized-laptop-stand','Anodized Aluminum Laptop Stand','Workspace',3299,'7616',['Space Grey','Brushed Silver'],['Ergonomic 18° angle','CNC machined aluminum','Silicone grip pads'],'Elevates your display for posture-friendly studio work.','https://images.unsplash.com/photo-1499951360447-b19be8fe80f5?auto=format&fit=crop&w=900&q=85'),
('stoneware-espresso-cup-set','Stoneware Espresso Cup Set','Lifestyle',1899,'6912',['Matte Charcoal','Sandstone'],['Set of 2 (90ml)','Hand-glazed stoneware','Dishwasher safe'],'Tactile, heat-retaining stoneware for morning espresso rituals.','https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=900&q=85'),
('gan-fast-charger-65w','GaN 65W Dual-Port Wall Charger','Electronics',2999,'8504',['Matte Black','Chalk White'],['65W USB-C PD','Dual-port output','Foldable Indian plug'],'Compact gallium nitride power for laptop and phone.','https://images.unsplash.com/photo-1649959223405-f927e0fc1e05?auto=format&fit=crop&w=900&q=85'),
('organic-cotton-heavyweight-tee','Organic Cotton Heavyweight Tee','Apparel',1999,'6109',['Off-White','Washed Black','Sage'],['280 GSM organic cotton','Boxy relaxed fit','Pre-shrunk'],'Structured everyday essential milled from combed Indian cotton.','https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=900&q=85'),
('wool-felt-desk-mat','Merino Wool Felt Desk Mat','Workspace',2499,'5602',['Anthracite','Heather Grey'],['900 x 400 mm','3mm German merino felt','Anti-slip natural base'],'Softens desk acoustics and frames your keyboard and mouse.','https://images.unsplash.com/photo-1593642632559-0c6d3fc62b89?auto=format&fit=crop&w=900&q=85'),
('polarized-acetate-sunglasses','Polarized Acetate Sunglasses','Apparel',4499,'9004',['Tortoiseshell','Matte Black'],['UV400 polarized lenses','Hand-finished acetate','Includes leather case'],'Architectural frames built for bright Indian afternoons.','https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=900&q=85')]
def run():
    Base.metadata.create_all(engine); db=SessionLocal()
    try:
        for p in PRODUCTS:
            existing = db.query(Product).filter_by(slug=p[0]).first()
            if not existing:
                db.add(Product(slug=p[0],name=p[1],category=p[2],price_inr=p[3],hsn_code=p[4],stock_qty=25,rating=4.7,reviews_count=32,variants_json=p[5],specs_json=p[6],image_url=p[8],description=p[7]))
            else:
                existing.image_url = p[8]
        for code,pct in [('WELCOME20',20),('ATELIER10',10)]:
            if not db.query(PromoCode).filter_by(code=code).first(): db.add(PromoCode(code=code,discount_pct=pct,active=True))
        user=db.query(User).filter_by(email='aarav.sharma@atelier.in').first()
        if not user:
            user=User(full_name='Aarav Sharma',email='aarav.sharma@atelier.in',password_hash=hash_password('Atelier@123'),phone='+919845072319',address_line='100 Feet Road, Indiranagar',city='Bengaluru',state='Karnataka',pincode='560038'); db.add(user); db.flush()
        else:
            user.phone = '+919845072319'
        db.commit(); print('ATELIER seed complete. Demo: aarav.sharma@atelier.in / Atelier@123')
    finally: db.close()
if __name__ == '__main__': run()

