import csv
import json
import xml.dom.minidom as xmlmd


def add_endpoints(collection_path, csv_path):
    with open(collection_path, "r") as raw_collection:
        collection = json.loads(raw_collection.read())

    with open(csv_path, "r") as raw_endpoints:
        endpoints = list(csv.DictReader(raw_endpoints, delimiter=";"))

    for entry in endpoints:
        app = entry["app"]
        method = entry["method"]
        endpoint = entry["endpoint"]
        interface = entry["interface"]
        body = entry["body"]
        bodyFormat = entry["bodyFormat"]
        caller = entry["caller"]
        if entry["queryParams"]:
            queryParams = entry["queryParams"].split(",")
        if entry["headers"]:
            headers = entry["headers"].split(",")


        endpoint_folder_name = f"{method.upper()} {endpoint}"

        layer = app.split("-")[0]
        
        if layer == "x":
            client_num = "{{" + f"{app}-client-num-external" + "}}"
            client_secret = "{{" + f"{app}-client-secret-external" + "}}"
        else:
            client_num = "{{" + f"{caller}-client-num" + "}}"
            client_secret = "{{" + f"{caller}-client-secret" + "}}"

        host = "{{" + f"{app}-host" + "}}"
        port = "{{" + f"{app}-port" + "}}"
    
        app_folder_exists = app in list(map(lambda folder: folder["name"], collection["item"]))

        if not app_folder_exists:
            collection["item"].append({
                "name": app,
                "item": []
            })

        endpoint_exists = endpoint_folder_name in list(list(map(lambda endpoint: endpoint["name"], folder["item"])) for folder in collection["item"] if folder["name"] == app)[0]
        if endpoint_exists:
            continue

        with open(f"assets/postman/request_template.json", "r") as template:
            postman_endpoint = json.loads(template.read())
        
        postman_endpoint["name"] = endpoint_folder_name

        if bodyFormat:
            with open("assets/postman/body_tests.json") as tests:
                body_tests = json.loads(tests.read())

            postman_endpoint["item"].insert(1, body_tests[0])
            postman_endpoint["item"].append(body_tests[1])

        for request in postman_endpoint["item"]:
            request["request"]["method"] = method

            request["request"]["header"][0]["value"] = client_num
            request["request"]["header"][1]["value"] = client_secret
                
            if layer == "x":
                request["request"]["header"].append({
                    "key": "x-interface",
                    "value": interface,
                    "type": "text"
                })
                
            if not request["name"].startswith("404"):
                request["request"]["url"]["raw"] = f"https://{host}:{port}/api/v1{endpoint}"
            else:
                request["request"]["url"]["raw"] = f"https://{host}:{port}/api/v1/invalidEndpoint"

            request["request"]["url"]["protocol"] = "https"
            request["request"]["url"]["host"].append(host)
            request["request"]["url"]["port"] = port
            request["request"]["url"]["path"] += endpoint.split("/")[1:]

            if queryParams:
                for param in queryParams:
                    request["request"]["url"]["query"] = []
                    request["request"]["url"]["query"].append({
                        "key": param,
                        "value": ""
                    })

            if request["name"].startswith("406"):
                request["request"]["header"].append({
                    "key": "Accept",
                    "value": "text/csv",
                    "type": "text"
                })

            if headers:
                for header in headers:
                    request["request"]["header"].append({
                        "key": header,
                        "value": "",
                        "type": "text"
                    })

            if bodyFormat:
                if request["name"].startswith("400"):
                    continue
                if bodyFormat == "json":
                    request["request"]["body"] = {
                        "mode": "raw",
                        "raw": json.dumps(json.loads(body), indent=2),
                        "options": {
                            "raw": {
                                "language": "json"
                            }
                        }
                    }

                elif bodyFormat == "xml":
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

                elif bodyFormat == "multipart":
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

                elif bodyFormat == "octet-stream":
                    if request["name"].startswith("415"):
                        request["request"]["header"].append({
                            "key": "Content-Type",
                            "value": "text/plain",
                            "type": "text"
                        })
                    
                    request["request"]["body"] = {
                        "mode": "file",
                        "file": {}
                    }


        for item in collection["item"]:
            if item["name"] == app:
                item["item"].append(postman_endpoint)
                break

    with open("assets/test.postman_collection.json", "w") as file:
        file.write(json.dumps(collection, indent=2))

        return True





add_endpoints("H:/Projects/Mule Butler/assets/test.postman_collection.json", "H:/Projects/Mule Butler/assets/postman/postman_endpoints.csv")