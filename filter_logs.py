import json


with open("assets/2025-08-12.log", "r") as logs:
    raw_logs = logs.readlines()

    for index, line in enumerate(raw_logs):
        if line.endswith(" - {\n"):
            raw_logs[index] = ",{\n"

        if line.startswith("2025") and not line.endswith("- {\n"):
            raw_logs[index] = ""

    clean_logs = "".join(raw_logs)

    if clean_logs.startswith(",{"):
        clean_logs_array = "[" + clean_logs.removeprefix(",") + "]"
    else:
        clean_logs_array = "[" + clean_logs + "]"

    logs_json = json.loads(clean_logs_array)

filter_fields = input("Insert field to search: ").split(".")

filter_value = input("Insert value to filter: ")


for index, log in enumerate(logs_json):
    temp_value = log
    for field in filter_fields:
        if field in temp_value:
            temp_value = temp_value[field]
        else:
            break

    if temp_value == filter_value:
        pass
    else:
        logs_json[index] = ""


filtered_logs = list(filter(None, logs_json))

print(json.dumps(filtered_logs, indent=2))