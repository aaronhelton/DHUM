import csv
import json
import requests
import time

serviceurl = 'https://py4e-data.dr-chuck.net/opengeo'

def geocode_school(name):
    coordinates = {'lat': 0, 'lon': 0}

    res = requests.get(serviceurl, params={'q': name})
    jsdata = json.loads(res.text)
    print(f'Getting {name} from {res.url}')
    
    if not jsdata or 'features' not in jsdata:
        print('==== Download error ===')
        print(jsdata)
        return coordinates

    if len(jsdata['features']) == 0:
        print('==== Object not found ====')
        return coordinates

    coordinates['lat'] = jsdata['features'][0]['properties']['lat']
    coordinates['lon'] = jsdata['features'][0]['properties']['lon']
    print('...found at', coordinates)
    return coordinates

seen_schools = []
finalists = []

count = 0
with open('finalists.csv') as csvfile:
    reader = csv.DictReader(csvfile)
    for finalist in reader:
        f_school = finalist['University']
        seen_school = list(filter(lambda x: x['name'] == f_school, seen_schools))
        if len(seen_school) == 1:
            # We don't need to resubmit the geocoding
            finalist['Coordinates'] = seen_school[0]['coordinates']
            finalist['lat'] = seen_school[0]['coordinates']['lat']
            finalist['lon'] = seen_school[0]['coordinates']['lon']
        else:
            # Cool down a bit
            if count > 100:
                count = 0
                time.sleep(20)

            if count % 10 == 0:
                time.sleep(5)
            
            # We haven't seen this school yet so look it up
            coordinates = geocode_school(f_school)
            seen_schools.append({'name': f_school, 'coordinates': coordinates})
            finalist['lat'] = coordinates['lat']
            finalist['lon'] = coordinates['lon']
            count += 1
        # While we're here, deal with the vet pref -> bool
        if finalist["Veterans' Preference"] == "0":
            finalist["Veterans' Preference"] = False
        else:
            finalist["Veterans' Preference"] = True
        finalists.append(finalist)

with open('finalists_geocoded.txt', 'w') as csvfile:
    fieldnames = ['Class','University','lat','lon','Degree','VetPref']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    for finalist in finalists:
        writer.writerow({
            'Class': finalist['Class'],
            'University': finalist['University'],
            'lat': finalist['lat'],
            'lon': finalist['lon'],
            'Degree': finalist['Degree'],
            'VetPref': finalist["Veterans' Preference"]
        })