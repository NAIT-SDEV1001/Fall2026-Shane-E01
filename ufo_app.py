import csv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

#create the object that handles incoming requests.
app = FastAPI()

#When a browser request a home page (/), call home() and send its response as HTML
@app.get("/", response_class=HTMLResponse)
def home()->str:#When the home page is requested execute this function
    return"<h1>Welcome to the UFO Sightings API!!!</h1>"

#function to read a csv file and return a list of dictionaries
def load_ufo_data(file_path: str)-> list[dict]:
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

#change get_sightings to return all sightings OR only sightings from a single country defined in a query parameter
def get_sightings(country:str ="")->list[dict]:
    sightings = load_ufo_data("data/sightings.csv")

    if country:
        sightings = [sighting  for sighting in sightings if sighting["country"].strip().lower() == country.strip().lower()]
              
    return sightings

#exercise: get get_sightings down to 5 lines of code instead of 9 (use list comprehension)



