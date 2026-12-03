# main file 

# imports
import customtkinter as ctk
import tkinter as tk

from customtkinter.windows.widgets import image
import StundenPlan as vplan
import pystray
from PIL import Image, ImageDraw
import threading


class Application: # class for graphical user interface 
    def __init__(self, root):
        self.root = root
        root.title("Stundenplan") # title of the interface
        root.geometry("520x380") # start resolution

        self.notebook1 = ctk.CTkTabview(root, width=520, height=380) # create tabs
        self.notebook1.add("Stundenplan")
        self.notebook1.add("Einstellungen")
        self.notebook1.place(x=0, y=0)

        self.class_label = ctk.CTkLabel(self.notebook1.tab("Einstellungen"), text="Klasse:") # new label for class settings
        self.class_label.place(x=10, y=32) # set position of class-label

        self.class_entry = ctk.CTkEntry(self.notebook1.tab("Einstellungen"), width=200) # new entry for class
        self.class_entry.place(x=10, y=60)

        self.table_frame = ctk.CTkFrame(self.notebook1.tab("Stundenplan"), width=460, height=300) # create field for plan table
        self.table_frame.pack(fill="both", expand=True, padx=10, pady=10) # set scale of field
        self.table_frame.place(x=30, y=55)  

        refresh_button = ctk.CTkButton(self.notebook1.tab("Stundenplan"), text="Aktualisieren", command=lambda: vplan.create_lesson_table(self.table_frame, self.class_entry.get())) # create button for refreshing manually
        refresh_button.place(x=30, y=20)

        self.root.protocol("WM_DELETE_WINDOW",self.minimize_to_tray) # closing button puts app in background

        # Tray-Icon starten
        self.create_tray_icon() # create tray icon 

    def create_tray_icon(self): # function for creating tray icon
        image = Image.new("RGB", (64, 64), "#292929") # create new image for tray icon
        draw = ImageDraw.Draw(image)
        draw.text((14, 23), "SP", fill="white")

        menu = pystray.Menu( # create menu for tray icon
            pystray.MenuItem( # add option to open the app window
                "Stundenplan öffnen",
                lambda: self.root.after(0, self.show_window)
            ),
            pystray.MenuItem( # add option to refresh the plan
                "Aktualisieren",
                lambda: self.root.after(0, vplan.create_lesson_table(self.table_frame, self.class_entry.get()))
            ),
            pystray.MenuItem( # add option to quit the app
                "Beenden",
                lambda: self.root.after(0, self.quit_app)
            )
        )

        self.tray_icon = pystray.Icon(
            "Stundenplan",
            image,
            "Stundenplan",
            menu
        )

        threading.Thread(
            target=self.tray_icon.run,
            daemon=True
        ).start()


    def show_window(self): # function to show the app window when clicking on the tray icon
        self.root.deiconify()
        self.root.lift()


    def minimize_to_tray(self): # function to minimize the app when user clicks on the close button
        self.root.withdraw()


    def quit_app(self): # function to quit the app when user clicks on the quit option in the tray icon menu
        self.tray_icon.stop()
        self.root.destroy()

if __name__ == "__main__":
    ctk.set_appearance_mode("dark") # set appearance mode to dark
    root = ctk.CTk()
    app = Application(root)
    root.after(30 * 60 * 1000, lambda: vplan.create_lesson_table(app.table_frame, app.class_entry.get())) # create first table after 30 minutes
    root.mainloop()