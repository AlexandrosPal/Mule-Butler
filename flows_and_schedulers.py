import xml.etree.ElementTree as ET

from utils.file_utils import get_all_xml_files, parse_xml

def toggle_schedulers(project_path, action):
    xml_files = get_all_xml_files(project_path)
    
    for file in xml_files:
        with open(file, "r") as xml:
            parsed_xml = parse_xml(xml.readlines())

            ns = {'mule': 'http://www.mulesoft.org/schema/mule/core'}
            all_flows = parsed_xml.findall(".//mule:flow", ns)

            for flow in all_flows:
                schedulers = flow.findall(".//mule:scheduler", ns)
                if schedulers:
                    if action == "stop":
                        if ("initialState" not in flow.attrib) or (flow.attrib["initialState"] == "started"):
                            flow.set("initialState", "stopped")
                    elif action == "start":
                        if ("initialState" in flow.attrib) or (flow.attrib["initialState"] == "stopped"):
                            flow.set("initialState", "started")

            tree = ET.ElementTree(parsed_xml)
            tree.write(file, encoding="utf-8", xml_declaration=True)