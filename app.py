from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import sqlite3, json, math
from pathlib import Path

BASE=Path(__file__).parent
DB=BASE/"katra.db"
app=FastAPI(title="Katra Heritage & Yatra Guide", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE/"static"), name="static")

PLACES=[
{"id":1,"name":"Shri Mata Vaishno Devi Bhawan","category":"Along the Yatra Trail","distance_from_katra":"13 km","altitude":"~5,200 ft","best_time":"March–October; winter for a quieter, snow-dusted journey","image_url":"https://images.unsplash.com/photo-1561361515-2d5e0e3b4e6b?auto=format&fit=crop&w=1200&q=85","short_summary":"The sacred cave shrine where the three natural Pindis embody Maha Kali, Maha Lakshmi and Maha Saraswati.","full_history":"Tradition tells of Mata Vaishnavi, an incarnation of the Divine Mother, who undertook spiritual practice in the Trikuta hills. In the Holy Cave, the Goddess is worshipped as three natural rock formations (Pindis), representing Maha Kali, Maha Lakshmi and Maha Saraswati. The story of the shrine is closely linked with Pandit Shridhar, a devoted Brahmin whose faith led to the discovery of the sacred cave. Over generations, devotees and rulers—including Dogra-era royal patronage associated with Maharaja Gulab Singh—helped support access and worship. The pilgrimage from Katra is commonly described as about 13 km to the Bhawan, along a well-established mountain route. The shrine's traditions are carried forward by millions of pilgrims each year.","insider_tip":"Register for the yatra before beginning; keep your ID and registration slip handy, and check official advisories for weather, crowd and route conditions."},
{"id":2,"name":"Ban Ganga","category":"Along the Yatra Trail","distance_from_katra":"~1 km","altitude":"~2,800 ft","best_time":"Early morning or evening","image_url":"https://images.unsplash.com/photo-1439853949127-fa647821eba0?auto=format&fit=crop&w=1200&q=85","short_summary":"A revered stream and the first traditional halt on the mountain pilgrimage.","full_history":"According to popular yatra legend, Mata Vaishnavi created Ban Ganga by striking the earth with an arrow when Langur Veer needed water. The stream is also associated with the Goddess washing her hair, which is why one tradition calls it Bal Ganga. Pilgrims have long regarded this waterway as a spiritually meaningful first stop before the climb. The place blends devotion with the sound of flowing water and the energy of the trail.","insider_tip":"If you plan to bathe, use designated areas and follow local instructions. Avoid entering the stream during heavy rain."},
{"id":3,"name":"Charan Paduka","category":"Along the Yatra Trail","distance_from_katra":"~2.5 km","altitude":"~3,380 ft","best_time":"Morning, before the trail gets busy","image_url":"https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=1200&q=85","short_summary":"A shrine marking the traditional place where the Goddess paused and left her footprints.","full_history":"The Charan Paduka shrine commemorates the point where, in the devotional narrative, Mata Vaishnavi paused on her ascent and looked back toward Bhairavnath. Her footprints are believed to have been imprinted on a rock slab, preserved as a sign of divine presence. Pilgrims pause here to offer prayers and reflect on the journey as a sequence of sacred milestones rather than simply a trek.","insider_tip":"Take a short pause here to hydrate and adjust your pace; the route continues uphill."},
{"id":4,"name":"Ardhkuwari Cave (Garbh Joon)","category":"Along the Yatra Trail","distance_from_katra":"~6 km","altitude":"~4,800 ft","best_time":"Weekdays and off-peak hours","image_url":"https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=85","short_summary":"The halfway cave associated with nine months of meditation and spiritual rebirth.","full_history":"The tradition says Mata Vaishnavi meditated in the narrow, womb-like cave for nine months while evading Bhairavnath. The cave is known as Garbh Joon, and passing through it is often interpreted symbolically as spiritual renewal or rebirth. Ardhkuwari is a major resting and devotional point along the route, where pilgrims can break their ascent and prepare for the remaining journey.","insider_tip":"Cave access and queues can vary considerably. Follow the current queue system and avoid carrying bulky bags through narrow passages."},
{"id":5,"name":"Bhairavnath Temple","category":"Along the Yatra Trail","distance_from_katra":"~1.5–2 km beyond Bhawan","altitude":"~6,600 ft","best_time":"After Bhawan darshan, as conditions permit","image_url":"https://images.unsplash.com/photo-1518005020951-eccb494ad742?auto=format&fit=crop&w=1200&q=85","short_summary":"The upper shrine traditionally visited after darshan at the Bhawan.","full_history":"The story recounts Bhairavnath pursuing Mata Vaishnavi and their final confrontation near the cave. When Bhairavnath recognized the Goddess's supreme Shakti, he sought forgiveness. Mata granted him a boon: devotees would traditionally complete their pilgrimage by visiting his shrine. The temple lies above the Bhawan, and the uphill approach can be demanding, especially in changing mountain weather.","insider_tip":"The final climb is steep in sections. Check route conditions, use a steady pace, and consider assistance if needed."},
{"id":6,"name":"Bhumika Mandir (Hansali)","category":"Local Katra Town Temples","distance_from_katra":"~1–2.5 km from railway station","altitude":"Katra town","best_time":"Morning","image_url":"https://images.unsplash.com/photo-1606293926075-69a00db6c2b4?auto=format&fit=crop&w=1200&q=85","short_summary":"A local tradition-rich shrine linked to Pandit Shridhar and the early yatra story.","full_history":"Local tradition places Bhumika Mandir among the earliest sacred stops associated with Mata Vaishno Devi's manifestation to Pandit Shridhar. The story tells of the Goddess appearing as a young girl, guiding Shridhar to host a miraculous bhandara for hundreds of guests despite the humble size of his home. The narrative also connects this place with Bhairavnath's first challenge. Oral accounts describe the shrine as several centuries old; precise dating varies across local sources, so its age is best understood as a heritage tradition rather than a verified archaeological date.","insider_tip":"Ask locally for the Hansali approach and temple timings, as small shrine schedules may change."},
{"id":7,"name":"Baba Aghar Jitto Temple","category":"Local Katra Town Temples","distance_from_katra":"~6 km, Katra–Reasi road","altitude":"Foothills","best_time":"During the annual mela; verify dates locally","image_url":"https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=1200&q=85","short_summary":"A memorial to the 15th-century farmer-saint whose story is central to Dogra folk memory.","full_history":"Baba Jitto, remembered as Jit Mal, is a revered figure in Dogra folk tradition and a devout farmer associated with Mata Vaishno Devi. The story describes his conflict with landlord Mehta Bir Singh over a share of the wheat harvest. In protest against exploitation and injustice, Baba Jitto sacrificed his life upon the harvested grain. His daughter Bua Kori is also remembered in the story. The shrine and annual gatherings preserve a powerful regional narrative about dignity, faith, land and justice.","insider_tip":"This is a meaningful heritage stop beyond the main yatra. Confirm transport and mela dates before planning a visit."},
{"id":8,"name":"Nau Devi Cave Temple","category":"Local Katra Town Temples","distance_from_katra":"~10 km","altitude":"Foothills","best_time":"Daylight hours","image_url":"https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1200&q=85","short_summary":"A quiet cave shrine associated with nine manifestations of the Divine Mother.","full_history":"Nau Devi is traditionally associated with nine forms of Goddess Durga, represented by natural rock formations worshipped as Pindis. The shrine's cave setting and narrow passage create a distinct devotional experience. Visitors often combine this peaceful stop with a short excursion from Katra. Cave conditions, access and crowd levels can change, so local guidance is useful.","insider_tip":"Wear footwear with grip and check cave access locally; avoid the narrow passage if it is uncomfortable or unsafe for you."},
{"id":9,"name":"Deva Mai Temple","category":"Local Katra Town Temples","distance_from_katra":"Near Katra / old approach","altitude":"Foothills","best_time":"Morning or early evening","image_url":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1200&q=85","short_summary":"A quieter shrine connected with local worship traditions and the old pilgrimage approach.","full_history":"Deva Mai Temple is associated in local devotional accounts with the lineage and early worship traditions surrounding Pandit Shridhar and the Mata Vaishno Devi pilgrimage. It offers a perspective on the sacred geography around Katra beyond the busiest route. The shrine's stories and practices are maintained through local oral tradition and worship.","insider_tip":"Treat this as a local heritage visit; ask residents about the best approach and whether the shrine is open."},
{"id":10,"name":"Baba Dhansar","category":"Nearby Heritage & Scenic Gems","distance_from_katra":"~13 km","altitude":"Karua Jheel area","best_time":"Spring through autumn; avoid flash-flood conditions","image_url":"https://images.unsplash.com/photo-1439066615861-d1af74d74000?auto=format&fit=crop&w=1200&q=85","short_summary":"A forested pilgrimage spot with limestone pools, cascades and a Shiva legend.","full_history":"The local legend tells of Baba Dhansar, described as the son of Vasudev, who sought Lord Shiva's help to protect villagers from a demon. The surrounding landscape is known for karst formations, clear pools and waterfalls, creating a striking natural setting alongside the shrine. The area is environmentally sensitive: water levels and trail conditions can change quickly during rain.","insider_tip":"Never swim or enter pools during rain or high flow. Keep the area clean and respect restricted zones."},
{"id":11,"name":"Dera Baba Banda Bahadur & Chenab Rail Bridge","category":"Nearby Heritage & Scenic Gems","distance_from_katra":"Reasi district (day trip)","altitude":"Chenab river valley","best_time":"Clear daylight; check transport and access","image_url":"https://images.unsplash.com/photo-1500534623283-312a3606eb4b?auto=format&fit=crop&w=1200&q=85","short_summary":"A historic Sikh shrine by the Chenab paired with a view of the engineering landmark railway arch.","full_history":"Dera Baba Banda Bahadur is a historic Sikh shrine associated with Banda Singh Bahadur, the warrior-saint and disciple of Guru Gobind Singh. The site is traditionally linked with his final years and is revered by Sikh devotees. A nearby excursion in Reasi district can also offer views toward the Chenab Rail Bridge, an extraordinary railway arch crossing in the Himalayan terrain, widely described as the world's highest railway arch bridge. Access to viewpoints and the bridge area is subject to security, road and local restrictions; visitors should use authorized public viewpoints only.","insider_tip":"Plan this as a separate day trip. Confirm road conditions and visit only authorized viewpoints—do not approach railway infrastructure or restricted areas."}
]
def conn():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS places (id INTEGER PRIMARY KEY, name TEXT, category TEXT, distance_from_katra TEXT, altitude TEXT, best_time TEXT, image_url TEXT, short_summary TEXT, full_history TEXT, insider_tip TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, kind TEXT NOT NULL, message TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        if c.execute("SELECT COUNT(*) FROM places").fetchone()[0]==0:
            c.executemany("INSERT INTO places VALUES (:id,:name,:category,:distance_from_katra,:altitude,:best_time,:image_url,:short_summary,:full_history,:insider_tip)",PLACES)
        c.commit()
init_db()

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE/"static/index.html").read_text(encoding="utf-8")

@app.get("/api/places")
def get_places(category:str|None=Query(None), search:str|None=Query(None)):
    with conn() as c:
        sql="SELECT * FROM places WHERE 1=1"; args=[]
        if category and category!="All":
            sql+=" AND category=?"; args.append(category)
        if search:
            sql+=" AND (name LIKE ? OR short_summary LIKE ? OR full_history LIKE ?)"; term=f"%{search}%"; args.extend([term,term,term])
        sql+=" ORDER BY id"
        return [dict(r) for r in c.execute(sql,args).fetchall()]

@app.get("/api/categories")
def categories():
    return ["All","Along the Yatra Trail","Local Katra Town Temples","Nearby Heritage & Scenic Gems"]

class PlannerInput(BaseModel):
    adults:int=Field(1,ge=0,le=30)
    seniors:int=Field(0,ge=0,le=30)
    children:int=Field(0,ge=0,le=30)
    mode:str="On Foot"
    days:int=Field(1,ge=1,le=14)
    stay:str="Budget"
    start:str="Katra"
@app.post("/api/calculate-yatra")
def calculate(payload:PlannerInput):
    people=payload.adults+payload.seniors+payload.children
    if people<1: return {"error":"Please add at least one traveller."}
    transport={"On Foot":0,"Pony":1800,"Palki":4500,"Battery Car":300,"Helicopter":4500}
    base=transport.get(payload.mode,0)
    perperson=base
    mode_label={"On Foot":"Walking pilgrimage","Pony":"Pony (indicative one-way allowance)","Palki":"Palki (indicative allowance)","Battery Car":"Battery car (route/availability dependent)","Helicopter":"Helicopter (indicative return allowance)"}.get(payload.mode,payload.mode)
    stayrate={"Budget":900,"Comfort":2200,"Premium":5000}.get(payload.stay,900)
    lodging=max(0,payload.days-1)*stayrate*people
    food=650*people*payload.days
    local=350*people
    registration=0
    transport_total=perperson*people
    total=lodging+food+local+transport_total+registration
    duration={"On Foot":"5–8 hours one way (varies by pace and queues)","Pony":"4–7 hours (route and waiting dependent)","Palki":"4–7 hours (availability dependent)","Battery Car":"Available on designated sections only; queue time varies","Helicopter":"Flight time is short; allow extra time for check-in and queues"}.get(payload.mode,"Depends on route")
    packing=["Government ID and yatra registration","Comfortable broken-in walking shoes","Light layers and rain protection","Water bottle; refill where permitted","Personal medicines and basic first aid","Small daypack, power bank and cash","Respectful clothing and waste-free essentials"]
    return {"travellers":people,"mode":mode_label,"days":payload.days,"currency":"INR","breakdown":[{"item":"Stay estimate","amount":lodging,"note":f"{payload.stay} stay, {max(0,payload.days-1)} night(s)"},{"item":"Food & refreshments","amount":food,"note":"₹650/person/day planning estimate"},{"item":"Local expenses","amount":local,"note":"Miscellaneous buffer estimate"},{"item":"Selected transport","amount":transport_total,"note":"Indicative; actual fares/availability may differ"},{"item":"Yatra registration","amount":registration,"note":"No charge assumed; verify official rules"}],"total_estimate":total,"duration_estimate":duration,"packing_advice":packing,"disclaimer":"Planning estimates only—not live tariffs, bookings or official prices. Confirm all rates, services, route status and registration requirements through official sources before travel."}

class ReviewIn(BaseModel):
    name:str=Field("Anonymous",max_length=60)
    kind:str=Field("Darshan experience",max_length=40)
    message:str=Field(...,min_length=8,max_length=700)
@app.get("/api/reviews")
def get_reviews():
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT id,name,kind,message,created_at FROM reviews ORDER BY id DESC LIMIT 50").fetchall()]
@app.post("/api/reviews")
def add_review(review:ReviewIn):
    with conn() as c:
        cur=c.execute("INSERT INTO reviews(name,kind,message) VALUES(?,?,?)",(review.name.strip() or "Anonymous",review.kind,review.message.strip()))
        c.commit()
        row=c.execute("SELECT id,name,kind,message,created_at FROM reviews WHERE id=?",(cur.lastrowid,)).fetchone()
        return dict(row)
@app.get("/api/health")
def health(): return {"status":"ok","database":"sqlite","places":len(PLACES)}
