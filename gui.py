import json
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk

from development import generate_basic_project_structure_http
from envrionment_properties import create_env_files, rename_env_files, compare_env_files, check_duplicate_properties, check_unused_properties, check_unknown_properties_references
from flows_and_schedulers import toggle_schedulers
from pom_tools import bump_pom_version, import_cloudhub_deployment_plugin, check_duplicate_dependencies, check_unused_modules
from postman import add_endpoints
from utils.file_utils import is_valid_mule_project
from utils.ui_utils import set_status_bar_message, create_pop_up_window, add_popup_window_close_button


class MuleButlerApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # Window settings
        self.title("Mule Butler")
        self.geometry("550x830")
        self.tk.call('tk', 'scaling', 1.2)
        self.configure(bg="#f5f5f5")
        self.iconbitmap("assets/logo.ico")

        # Variables
        self.project_path_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")

        # Build UI
        self.create_title()
        self.create_project_selector()
        self.create_feature_buttons()
        self.place_logo()
        self.create_status_bar()

    # ---------- UI Sections ----------
    def create_title(self):
        title_label = tk.Label(
            self, text="Mule Butler", font=("Arial", 20, "bold"), bg="#f5f5f5"
        )
        title_label.pack(pady=10)


    def create_project_selector(self):
        frame_project = tk.Frame(self, bg="#f5f5f5")
        frame_project.pack(pady=10)

        tk.Entry(frame_project, textvariable=self.project_path_var, width=50).pack(
            side="left", padx=5
        )
        tk.Button(
            frame_project, text="Select a project", command=self.select_folder,
            bg="#4CAF50", fg="white"
        ).pack(side="left", padx=5)


    def create_feature_buttons(self):
        frame_features = tk.Frame(self, bg="#f5f5f5")
        frame_features.pack(pady=20)

        features = {
            "Flows & Schedulers": [
                "Start All Schedulers",
                "Stop All Schedulers"
            ],
            "Environment Properties": [
                "Rename Env Files",
                "Compare Env Files",
                "Check Duplicate Properties",
                "Check Unused Properties",
                "Check Unknown Properties References"
            ],
            "POM Tools": [
                "Check Duplicate Dependencies",
                "Check Unused Modules"
            ],
            "Postman Tools": [
                "Import Endpoints to Collection"
            ],
            "Development": [
                "Generate basic project structure (HTTP)"
            ]
        }

        for index, (category, actions) in enumerate(features.items()):
            last_index = len(features.items()) - 1
            if index != last_index:
                pad_y = 5
            else:
                pad_y = 0
            cat_frame = tk.LabelFrame(
                frame_features, text=category, bg="#f5f5f5", padx=10, pady=10
            )
            cat_frame.pack(fill="x", pady=pad_y)

            for action in actions:
                tk.Button(
                    cat_frame, text=action, width=40,
                    command=lambda a=action: self.run_action(a),
                    bg="#2196F3", fg="white"
                ).pack(pady=2)


    def place_logo(self):
        self.logo = tk.PhotoImage(file="assets/logo_small.png")

        label = tk.Label(self, image=self.logo, bg=self['bg'])
        label.image = self.logo
        label.pack(pady=5)


    def create_status_bar(self):
        status_bar = tk.Label(self, textvariable=self.status_var, relief="sunken", anchor="w", bg="white")
        status_bar.pack(side="bottom", fill="x")


    def select_folder(self):
        folder = filedialog.askdirectory()

        if not is_valid_mule_project(folder):
            set_status_bar_message(self, "Please select a valid mule project.")
            return None

        elif folder:
            self.project_path_var.set(folder)
            set_status_bar_message(self, f"Project loaded from: {folder}")


    def run_action(self, action_name):
        project_path = self.project_path_var.get()

        if not project_path and action_name != "Import Endpoints to Collection":
            set_status_bar_message(self, "Please select a project folder first.")
            return None

        match action_name:
            case "Start All Schedulers":
                toggle_schedulers(project_path, "start")
                set_status_bar_message(self, f"Schedulers stopped in {project_path}")

            case "Stop All Schedulers":
                toggle_schedulers(project_path, "stop")
                set_status_bar_message(self, f"Schedulers stopped in {project_path}")
                    
            case "Create Env Files":
                create_env_files(project_path)
                set_status_bar_message(self, f"Environment files created at {project_path}")

            case "Rename Env Files":
                self.open_rename_popup(project_path)

            case "Compare Env Files":
                inconsistencies = compare_env_files(project_path)

                if inconsistencies:
                    self.open_inconsistencies_popup(inconsistencies)
                else:
                    set_status_bar_message(self, "All properties are aligned")

            case "Check Duplicate Properties":
                duplicate_properties = check_duplicate_properties(project_path)

                if duplicate_properties:
                    self.open_duplicate_properties_popup(duplicate_properties)
                else:
                    set_status_bar_message(self, "All properties are unique")

            case "Check Unused Properties":
                unused_properties = check_unused_properties(project_path)
                
                if unused_properties:
                    self.open_unused_properties_popup(unused_properties)
                else:
                    set_status_bar_message(self, "All properties are in use")

            case "Check Unknown Properties References":
                unknown_properties_references = check_unknown_properties_references(project_path)

                if unknown_properties_references:
                    self.open_unknown_properties_references_popup(unknown_properties_references)
                else:
                    set_status_bar_message(self, "All properties references are valid")

            case "Version Bumper Minor":
                bump_pom_version(project_path, "minor")
                set_status_bar_message(self, "Minor POM version bumped")
            
            case "Version Bumper Patch":
                bump_pom_version(project_path, "patch")
                set_status_bar_message(self, "Minor POM version bumped")

            case "Insert CloudHub 2.0 Plugin":
                import_cloudhub_deployment_plugin(project_path)
                set_status_bar_message(self, f"Plugin imported")

            case "Check Duplicate Dependencies":
                duplicate_dependencies = check_duplicate_dependencies(project_path)

                if duplicate_dependencies:
                    self.open_duplicate_dependencies_popup(duplicate_dependencies)
                else:
                    set_status_bar_message(self, f"All dependencies are unique")

            case "Check Unused Modules":
                unused_modules, module_information_to_ns_map = check_unused_modules(project_path)

                if unused_modules:
                    self.open_unused_modules_popup(unused_modules, module_information_to_ns_map)
                else:
                    set_status_bar_message(self, f"All modules are used")

            case "Import Endpoints to Collection":
                self.open_import_endpoints_to_collection_popup()

            case "Generate basic project structure (HTTP)":
                generate_basic_project_structure_http(project_path)
                set_status_bar_message(self, f"Basic structure implemented")


    def open_rename_popup(self, project_path):
        popup = tk.Toplevel(self)
        popup.title("Rename Environment Files")
        popup.geometry("300x150")
        popup.configure(bg="#f5f5f5")

        tk.Label(popup, text="Old Environment:", bg="#f5f5f5").pack(pady=5)
        old_env_var = tk.StringVar()
        tk.Entry(popup, textvariable=old_env_var).pack()

        tk.Label(popup, text="New Environment:", bg="#f5f5f5").pack(pady=5)
        new_env_var = tk.StringVar()
        tk.Entry(popup, textvariable=new_env_var).pack()

        def rename_action():
            old_env = old_env_var.get().strip()
            new_env = new_env_var.get().strip()
            if not old_env or not new_env:
                set_status_bar_message(self, "Please fill in both environment fields.")
                return
            rename_env_files(project_path, old_env, new_env)

            popup.destroy()

        tk.Button(popup, text="Rename", command=rename_action, bg="#2196F3", fg="white").pack(pady=10)


    def open_inconsistencies_popup(self, inconsistencies):
        popup, frame = create_pop_up_window(self)

        tk.Label( frame, text="Detected Property Inconsistencies", font=("Arial", 13, "bold"), bg="#f5f5f5", fg="#333").pack(anchor="w", pady=(0, 10))

        for inconsistency in inconsistencies:
            env = list(inconsistency.keys())[0]

            env_frame = tk.Frame(frame, bg="white", relief="solid", borderwidth=1)
            env_frame.pack(fill="x", pady=5)

            tk.Label( env_frame, text=f"Env: {env}", font=("Arial", 11, "bold"), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))

            for prop in inconsistency[env]:
                tk.Label( env_frame, text=f"• {prop}", font=("Arial", 10), bg="white", anchor="w").pack(fill="x", padx=15, pady=1)

        add_popup_window_close_button(popup, frame)


    def open_duplicate_properties_popup(self, duplicate_properties):
        popup, frame = create_pop_up_window(self)

        tk.Label( frame, text="Detected duplicate properties", font=("Arial", 13, "bold"), bg="#f5f5f5", fg="#333").pack(anchor="w", pady=(0, 10))

        for property in duplicate_properties:
            property_frame = tk.Frame(frame, bg="white", relief="solid", borderwidth=1)
            property_frame.pack(fill="x", pady=5)

            tk.Label(property_frame, text=f"Environment: {property[0]}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))
            tk.Label(property_frame, text=f"File: {property[1]}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))
            tk.Label(property_frame, text=f"Property: {property[2]}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))

        add_popup_window_close_button(popup, frame)


    def open_unused_properties_popup(self, unused_properties):
        popup, frame = create_pop_up_window(self)

        tk.Label(frame, text="Detected unused properties", font=("Arial", 13, "bold"), bg="#f5f5f5", fg="#333").pack(anchor="w", pady=(0, 10))
        
        properties_frame = tk.Frame(frame, bg="white", relief="solid", borderwidth=1)
        properties_frame.pack(fill="x", pady=5)

        for property in unused_properties:
            tk.Label(properties_frame, text=property, font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))

        add_popup_window_close_button(popup, frame)


    def open_unknown_properties_references_popup(self, unknown_properties_references):
        popup, frame = create_pop_up_window(self)

        tk.Label(frame, text="Detected unknown_properties_references", font=("Arial", 13, "bold"), bg="#f5f5f5", fg="#333").pack(anchor="w", pady=(0, 10))

        properties_frame = tk.Frame(frame, bg="white", relief="solid", borderwidth=1)
        properties_frame.pack(fill="x", pady=5)

        for property in unknown_properties_references:
            tk.Label(properties_frame, text=property, font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))

        add_popup_window_close_button(popup, frame)


    def open_duplicate_dependencies_popup(self, duplicate_dependencies):
        popup, frame = create_pop_up_window(self)

        tk.Label(frame, text="Detected duplicate dependencies", font=("Arial", 13, "bold"), bg="#f5f5f5", fg="#333").pack(anchor="w", pady=(0, 10))
        
        for dependency in duplicate_dependencies:
            dependency_frame = tk.Frame(frame, bg="white", relief="solid", borderwidth=1)
            dependency_frame.pack(fill="x", pady=5)

            tk.Label(dependency_frame, text=f"Group ID: {dependency[0]}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))
            tk.Label(dependency_frame, text=f"Artifact ID: {dependency[1]}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))
            tk.Label(dependency_frame, text=f"Version: {dependency[2]}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))

        add_popup_window_close_button(popup, frame)


    def open_unused_modules_popup(self, unused_modules, module_information_to_ns_map):
        popup, frame = create_pop_up_window(self)

        tk.Label(frame, text="Detected unused modules", 
                font=("Arial", 13, "bold"), bg="#f5f5f5", fg="#333").pack(anchor="w", pady=(0, 10))

        for ns in unused_modules:
            group_id = module_information_to_ns_map[ns]["group_id"]
            artifact_id = module_information_to_ns_map[ns]["artifact_id"]
            version = module_information_to_ns_map[ns]["version"]

            properties_frame = tk.Frame(frame, bg="white", relief="solid", borderwidth=1)
            properties_frame.pack(fill="x", pady=5)

            tk.Label(properties_frame, text=f"Group ID: {group_id}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))
            tk.Label(properties_frame, text=f"Artifact ID: {artifact_id}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))
            tk.Label(properties_frame, text=f"Version: {version}", font=("Arial", 11), bg="white", anchor="w").pack(fill="x", padx=8, pady=(5, 2))

        add_popup_window_close_button(popup, frame)


    def open_import_endpoints_to_collection_popup(self):
        def select_collection():
            collection = filedialog.askopenfilename(
                title="Select JSON file",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            if collection:
                selected_collection_label_text.set(f"Selected: {collection}")
                selected_collection_path.set(collection)

        def select_csv():
            csv = filedialog.askopenfilename(
                title="Select CSV file",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            if csv:
                selected_csv_label_text.set(f"Selected: {csv}")
                selected_csv_path.set(csv)

        def add_endpoints_process(selected_collection_path, selected_csv_path):
            modified_collection = add_endpoints(selected_collection_path, selected_csv_path)
            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )

            if file_path:
                with open(file_path, "w") as file:
                    json.dump(json.loads(modified_collection), file, indent=2)

        selected_collection_label_text = tk.StringVar(value="No collection selected")
        selected_csv_label_text = tk.StringVar(value="No csv selected")
        selected_collection_path = tk.StringVar(value="")
        selected_csv_path = tk.StringVar(value="")

        popup, frame = create_pop_up_window(self)
        popup.geometry("280x370")

        tk.Label( frame, text="Import Endpoints to Collection", font=("Arial", 14, "bold"), bg="#f5f5f5", fg="#333") \
            .pack(anchor="w", pady=(0, 20))

        collection_frame = tk.Frame(frame, bg="#f5f5f5")
        collection_frame.pack(fill="x", pady=(0, 15))
        tk.Button( collection_frame, text="Select an exported collection", command=select_collection, bg="#2196F3", fg="white", padx=10, pady=5) \
            .pack()
 
        tk.Label( collection_frame, textvariable=selected_collection_label_text, font=("Arial", 11), bg="#f5f5f5", fg="#333", anchor="w", justify="left", wraplength=400) \
            .pack()

        csv_frame = tk.Frame(frame, bg="#f5f5f5")
        csv_frame.pack(fill="x", pady=(0, 20))
        tk.Button( csv_frame, text="Select a CSV", command=select_csv, bg="#2196F3", fg="white", padx=10, pady=5) \
            .pack()
 
        tk.Label( csv_frame, textvariable=selected_csv_label_text, font=("Arial", 11), bg="#f5f5f5", fg="#333", anchor="w", justify="left", wraplength=400) \
            .pack()
        
        tk.Button( frame, text="Import Endpoints", command=lambda: add_endpoints_process(selected_collection_path.get(), selected_csv_path.get()), bg="#2196F3", fg="white", padx=15, pady=8) \
            .pack(pady=(0, 10))


        add_popup_window_close_button(popup, frame)





if __name__ == "__main__":
    app = MuleButlerApp()
    app.mainloop()
