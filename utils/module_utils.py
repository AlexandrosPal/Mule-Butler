import csv
import json
import urllib.request
import xml.etree.ElementTree as ET


def get_saved_modules_namespaces():
    with open("assets/modules-namespaces.csv") as raw_csv:
        parsed_csv = list(csv.DictReader(raw_csv, delimiter=","))
    
    return parsed_csv


def save_module_namespace(group_id, artifact_id, namespace):
    with open("assets/modules-namespaces.csv", "a", newline="") as raw_csv:
        csv_writer = csv.writer(raw_csv, delimiter=",")
        csv_writer.writerow([group_id, artifact_id, namespace])

    return True


def retrieve_module_namespace(group_id, artifact_id, version):
    if group_id != "com.mulesoft.connectors":
        return
    
    module_url = f"https://anypoint.mulesoft.com/exchange/api/v2/assets/{group_id}/{artifact_id}/asset"        
    with urllib.request.urlopen(module_url) as response:
        response = response.read().decode()
        parsed_response = json.loads(response)

        module_metadata_url = list(filter(lambda file: file["packaging"] == "json", parsed_response["files"]))[0]["downloadURL"]
        
        with urllib.request.urlopen(module_metadata_url) as response:
            response = response.read().decode()
            parsed_response = json.loads(response)

            module_namespace = parsed_response["xmlDsl"]["namespace"].split("/")[-1]
            
            return module_namespace