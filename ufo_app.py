import csv
from fastapi import FastAPI, Body, HTTPException
from fastapi.responses import HTMLResponse

#create the object that handles incoming requests.
app = FastAPI()

#When a browser request a home page (/), call home() and send its response as HTML
@app.get("/", response_class=HTMLResponse)
def home()->str:#When the home page is requested execute this function
    return"<h1>Welcome to the UFO Sightings API!!!</h1>"

#function to read a csv file and return a list of dictionaries
def load_data(file_path: str)-> list[dict]:
    sightings = []#empty to list to hold sightings from the file

    with open(file_path,mode = 'r', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)

        for row in csv_reader:
            sightings.append(row)

    #Return the list of dictionaries from the file
    return sightings

# Handle when there is a request for ufo_sightings.
#tell FastAPI to call the function below for get requests to /ufo_sightings

@app.get("/ufo_sightings")
# def get_sightings()->list[dict]:
#     return load_ufo_data("data/sightings.csv")
# The data returned to the browser is being served back by FastAPI as JSON

#adjust get_sightings() to allow search for:
#ALL SIGHTINGS
#SIGHTINGS BY COUNTRY
#SIGHTINGS BY COUNTRY AND STATE
# http://127.0.0.1:8000/ufo_sightings?country=ca&state=ab
def get_sightings(country:str ="",state: str = "", page: int = 1,per_page:int = 10)->list[dict]:
    sightings = load_data("data/sightings.csv")
    country = country.strip().lower()
    state = state.strip().lower()

    if country:
       sightings = [sighting for sighting in sightings if sighting['country'] == country 
        and (not state or sighting['state'] == state)]   
    start = (page -1) * per_page#starting index
    end = start + per_page#ending index       
    return sightings [start:end]

#Create another endpoint called /research
#list all the research stations
@app.get("/research")
def research_stations()->list:
    stations = load_data("data/research_stations.csv")
    return stations

@app.post("/add_research_station", status_code= 201)#add record succeeded
#Body() means the value for the parameter is coming from JSON
def add_research_station(name: str = Body(default = ""),location: str = Body(default=""))-> dict:
    if not name or not location:
        raise HTTPException(status_code=401,detail = "name and location are required")
    with open('data/research_stations.csv', mode ='a',newline = '',encoding = 'utf-8')as file:
        field_names=['name','location']
        writer = csv.DictWriter(file,field_names)
        writer.writerow({'name':name,'location':location})
    return {'message':'Research stations added succesfully'}



