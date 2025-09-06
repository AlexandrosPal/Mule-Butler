import csv
from functools import reduce
import json
import xml.dom.minidom as xmlmd


def add_endpoints(collection_path, csv_path):
    # Get collction and CSV variables
    with open(collection_path, "r", encoding="utf-8") as raw_collection:
        collection = json.loads(raw_collection.read())

    with open(csv_path, "r") as raw_endpoints:
        endpoints = list(csv.DictReader(raw_endpoints, delimiter=";"))

    # Track all apps and endpoints in the collection
    endpoint_tracker = {}
    for app in collection["item"]:
        app_name = app["name"]
        if app_name not in endpoint_tracker:
            endpoint_tracker[app_name] = []
        for endpoint in app["item"]:
            endpoint_name = endpoint["name"]
            endpoint_tracker[app_name].append(endpoint_name)

    for entry in endpoints:
        # Variables
        app = entry["app"]
        method = entry["method"]
        endpoint = entry["endpoint"]
        interface = entry["interface"]
        body = entry["body"]
        bodyFormat = entry["bodyFormat"]
        caller = entry["caller"]
        queryParams = []
        headers = []
        host = "{{" + f"{app}-host" + "}}"
        port = "{{" + f"{app}-port" + "}}"
        endpoint_folder_name = f"{method.upper()} {endpoint}"
        layer = app.split("-")[0]
        app_folder_exists = app in endpoint_tracker

        if entry["queryParams"]:
            queryParams = entry["queryParams"].split(",")

        if entry["headers"]:
            headers = entry["headers"].split(",")
        
        if layer == "x":
            client_num = "{{" + f"{app}-client-num-external" + "}}"
            client_secret = "{{" + f"{app}-client-secret-external" + "}}"
        else:
            client_num = "{{" + f"{caller}-client-num" + "}}"
            client_secret = "{{" + f"{caller}-client-secret" + "}}"

        # Add app & endpoint folder if missing
        if not app_folder_exists:
            endpoint_tracker[app] = []
            collection["item"].append({
                "name": app,
                "item": []
            })

        endpoint_exists = endpoint_folder_name in endpoint_tracker[app]
        if endpoint_exists:
            continue
        else:
            endpoint_tracker[app].append(endpoint_folder_name)

        ### Handle endpoint requests
        with open(f"assets/postman/request_template.json", "r") as template:
            postman_endpoint = json.loads(template.read())
        
        postman_endpoint["name"] = endpoint_folder_name

        # Add requests for 400 & 415 status codes
        if bodyFormat:
            with open("assets/postman/body_tests.json") as tests:
                body_tests = json.loads(tests.read())

            postman_endpoint["item"].insert(1, body_tests[0])
            postman_endpoint["item"].append(body_tests[1])

        # Fill request templates with information
        for request in postman_endpoint["item"]:
            request["request"]["method"] = method

            # Add standard headers
            request["request"]["header"][0]["value"] = client_num
            request["request"]["header"][1]["value"] = client_secret
                
            if layer != "x":
                request["request"]["header"].append({
                    "key": "x-interface",
                    "value": interface,
                    "type": "text"
                })
            
            # Add URL information
            if not request["name"].startswith("404"):
                request["request"]["url"]["raw"] = f"https://{host}:{port}/api/v1{endpoint}"
                request["request"]["url"]["path"] += endpoint.split("/")[1:]
            else:
                request["request"]["url"]["raw"] = f"https://{host}:{port}/api/v1/invalidEndpoint"
                request["request"]["url"]["path"].append("invalidEndpoint")

            request["request"]["url"]["protocol"] = "https"
            request["request"]["url"]["host"].append(host)
            request["request"]["url"]["port"] = port

            # Add query params
            if queryParams and not request["name"].startswith("400"):
                request["request"]["url"]["query"] = []
                for param in queryParams:
                    request["request"]["url"]["query"].append({
                        "key": param,
                        "value": ""
                    })

            # Add error headers
            if request["name"].startswith("406"):
                request["request"]["header"].append({
                    "key": "Accept",
                    "value": "text/csv",
                    "type": "text"
                })
            elif request["name"].startswith("415"):
                request["request"]["header"].append({
                    "key": "Content-Type",
                    "value": "text/plain",
                    "type": "text"
                })

            # Add headers
            if headers and not request["name"].startswith("400"):
                for header in headers:
                    request["request"]["header"].append({
                        "key": header,
                        "value": "",
                        "type": "text"
                    })

            # Add body based on format
            if bodyFormat and not request["name"].startswith("400"):
                match bodyFormat:
                    case "json":
                        request["request"]["body"] = {
                            "mode": "raw",
                            "raw": json.dumps(json.loads(body), indent=2),
                            "options": {
                                "raw": {
                                    "language": "json"
                                }
                            }
                        }

                    case "xml":
                        parsed_xml = xmlmd.parseString(body)
                        parsed_xml = parsed_xml.toprettyxml(indent="  ")

                        request["request"]["body"] = {
                            "mode": "raw",
                            "raw": parsed_xml,
                            "options": {
                                "raw": {
                                    "language": "xml"
                                }
                            }
                        }

                    case "multipart":
                        fields = body.split(",")

                        request["request"]["body"] = {
                            "mode": "formdata",
                            "formdata": []
                        }

                        for field in fields:
                            if field == "data":
                                field_type = "file"
                                request["request"]["body"]["formdata"].append({
                                    "key": field,
                                    "type": field_type,
                                    "src": []
                                })
                            else:
                                field_type = "text"
                                request["request"]["body"]["formdata"].append({
                                    "key": field,
                                    "value": "",
                                    "type": field_type
                                })

                    case "octet-stream":                        
                        request["request"]["body"] = {
                            "mode": "file",
                            "file": {}
                        }

        # Add endpoint folder to correct app folder in collection
        for item in collection["item"]:
            if item["name"] == app:
                item["item"].append(postman_endpoint)
                break
    
    # Sort whole collection
    sort_order = {"x": 0, "p": 1, "s": 2}
    collection["item"] = sorted(
        sorted(
            collection["item"],
            key=lambda app: app["name"][2]
        ),
        key=lambda app: sort_order[app["name"][0]]
    )
    for app_folder in collection["item"]:
        app_folder["item"] = sorted(
            app_folder["item"],
            key=lambda endpoint: endpoint["name"]
        )

    return json.dumps(collection, indent=2)