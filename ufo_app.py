#pip freeze > requirements.txt will create a text file with all the packages(versions) that are part of the venv
#pip install -r requirements.txt will install all the packages(versions) that  are on the requirements.txt file


# fastapi dev ufo_app.py
import csv
from fastapi import FastAPI,HTTPException,Body
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field,ConfigDict

#create the object that handles incoming requests.
app = FastAPI()

#When a browser request a home page (/), call home() and send its response as HTML
@app.get("/", response_class=HTMLResponse)
def home()->str:#When the home page is requested execute this function
    return"<h1>Welcome to the UFO Sightings API</h1>"

def load_ufo_data(file_path:str)->list[dict]:
    sightings = []

    with open(file_path,mode = 'r',encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            sightings.append(row)
    return sightings


#Change the ufo_sightings endpoint to allow filter by country AND state: http://127.0.0.1:8000/ufo_sightings?country=ca&state=ab
#All
#Country
#Country and State

@app.get("/ufo_sightings")
def get_sightings(country:str = "", state: str = "",page: int = 1,per_page: int = 10)->list[dict]:
    sightings = load_ufo_data('data/sightings.csv')

    if country:#if country was provided
        #define a new sightings list
        #go through sightings. keep sightings that match country.if state was provided also match state, otherwise just match country
        sightings = [sighting for sighting in sightings if sighting['country'] == country 
                     and (not state or sighting['state'] == state)]   
    #Add Paging logic
    start = (page - 1) * per_page#starting index
    end = start + per_page#end index
    return sightings[start:end]


#PYDANTIC MODELS
class ResearchStation(BaseModel):
    name: str = Field(min_length=4, max_length=20)
    location: str
    capacity: int = Field(ge=0, le=20)
    model_config = ConfigDict(str_strip_whitespace=True)

@app.post("/add_research_station", status_code = 201)#Add record succeeded
def add_research_station(station:ResearchStation)->dict:#Body(get values from JSON)
    # if not name or not location:
    #     raise HTTPException(status_code = 401, detail = 'Name and Location are required')
    with open('data/research_stations.csv', mode = 'a', newline ='', encoding = 'utf-8')as file:
        field_names=['name','location'] 
        writer = csv.DictWriter(file,fieldnames=field_names)   
        writer.writerow({'name': station.name,'location':station.location})
    return {'message': 'Research station added succefully'}
    

#Report sighting
@app.post("/report_sighting", status_code = 201)
def report_sighting (city: str = (Body(default = '')),state: str = (Body(default = '')),country: str = (Body(default = '')))->dict:
    if not city:
        raise HTTPException(status_code=400, detail="City is required")
    if not state.strip():
        raise HTTPException(status_code=400, detail="State is required")
    if not country.strip():
        raise HTTPException(status_code=400, detail="Country is required")
    with open("data/reported_sightings.csv",mode='a',newline='', encoding = 'utf-8')as file:
        fieldnames = ['city', 'state', 'country']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow({'city':city.strip(),'state':state.strip(),'country':country.strip()})
    return {"message": "Sighting has been reported!"}