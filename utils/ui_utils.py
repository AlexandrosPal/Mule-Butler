import tkinter as tk


def set_status_bar_message(self, message):
    self.status_var.set(message)

    return True


def create_pop_up_window(self):
    popup = tk.Toplevel(self)
    popup.title("Unused modules")
    popup.configure(bg="#f5f5f5", padx=15, pady=15)

    popup.geometry("400x500")

    popup.transient(self)
    popup.grab_set()
    popup.lift()

    canvas = tk.Canvas(popup, bg="#f5f5f5", highlightthickness=0, width=350)
    scrollbar = tk.Scrollbar(popup, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas, bg="#f5f5f5")

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    return popup, scroll_frame


def add_popup_window_close_button(popup, frame):
    tk.Button(frame, text="Close", command=popup.destroy, 
        bg="#2196F3", fg="white", relief="flat", 
        font=("Arial", 10, "bold"), padx=12, pady=4).pack(pady=(10, 0))
    
    return True