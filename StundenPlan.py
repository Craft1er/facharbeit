# file filled with functions used in main.py

# imports 
import requests
import xml.etree.ElementTree as ET
import customtkinter as ctk
import asyncio
from desktop_notifier import DesktopNotifier
import threading

url = "https://vertretungsplan-api.ljnaumi.workers.dev/" # url for the worker

response = requests.get(url, timeout=15) # request to the worker with a timeout of 15 seconds
response.raise_for_status() # check if the request was successful   

xml_text = response.text # get the text of the response

root = ET.fromstring(xml_text) # convert the XML text into an ElementTree object

notifier = DesktopNotifier( # set the application name for notifications
    app_name="Stundenplan",
)

notification_loop = asyncio.new_event_loop() # create a new asyncio event loop for notifications

def start_notification_loop(): # function to start the notification event loop
    asyncio.set_event_loop(notification_loop) # assign the event loop to the current thread
    notification_loop.run_forever() # keep the event loop running continuously

notification_thread = threading.Thread(
    target=start_notification_loop, # run the notification loop in a separate thread
    daemon=True # automatically stop the thread when the main program exits
)

notification_thread.start() # start the notification thread

for aktion in root.findall('.//aktion'): # iterate through all substitution entries in the XML
    klasse = aktion.find('klasse').text # get the affected class
    stunde = aktion.find('stunde').text # get the affected lesson
    fach = aktion.find('fach').text # get the subject
    lehrer = aktion.find('lehrer').text # get the teacher
    raum = aktion.find('raum').text # get the classroom

def get_lessons(class_name: str): # function to get all substitution lessons for a specific class
    lessons = []
    for aktion in root.findall('.//aktion'):
        klasse = aktion.find('klasse').text
        class_list = [c.strip() for c in klasse.split(',')]
        if class_name not in class_list:
            continue
        stunde = aktion.find('stunde').text
        fach = aktion.find('fach').text
        lehrer = aktion.find('lehrer').text
        raum = aktion.find('raum').text
        lessons.append(f"{klasse} - {stunde} - {fach} - {lehrer} - {raum}")
    lessons_string = "\n".join(lessons) # combine all lessons into one string, separated by line breaks
    return lessons_string

def refresh_lessons(class_name: str): # function to refresh the lessons for a specific class
    lessons = get_lessons(class_name)
    return lessons

def notify_send(title, message): # function to send notifications
    future = asyncio.run_coroutine_threadsafe(
        notifier.send(
            title=title, # set the notification title
            message=message # set the notification message
        ),
        notification_loop
    )

    def handle_result(future): # function to handle the result of the notification
        try:
            future.result() # check whether the notification was sent successfully
        except Exception as error:
            print("Benachrichtigungsfehler:", error) # print an error message if sending failed

    future.add_done_callback(handle_result) # execute the result handler when the notification task finishes

plan_data = { # debugging dictionary to store the last plan data
    "class": "",
    "actions": 0,
    "lessons": 0
}

def create_lesson_table(parent, class_name: str): # function to create a table with the lessons for the given class
    for widget in parent.winfo_children(): # destroy all widgets in the parent frame to refresh the table
        widget.destroy()

    headers = ["Klasse", "Stunde", "Fach", "Lehrer", "Raum"] # headers for the table

    for column, header in enumerate(headers): # create header labels for the table
        label = ctk.CTkLabel(
            parent,
            text=header,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#343638",
            corner_radius=5
        )
        label.grid(row=0, column=column, padx=5, pady=5, sticky="ew")

    lessons = []

    for aktion in root.findall('.//aktion'): # load all lessons for the given class from the XML data
        klasse = aktion.find('klasse').text or ""
        
        class_list = [c.strip() for c in klasse.split(',')]

        if class_name not in class_list:
            continue

        stunde = aktion.find('stunde').text or "-"
        fach = aktion.find('fach').text or "-"
        lehrer = aktion.find('lehrer').text or "-"
        raum = aktion.find('raum').text or "-"

        lessons.append([klasse, stunde, fach, lehrer, raum])

    print("Gesuchte Klasse:", repr(class_name))
    print("Aktionen insgesamt:", len(root.findall('.//aktion')))
    print("Gefundene Stunden:", len(lessons))

    for lesson in lessons:
        print(lesson)

    for row, lesson in enumerate(lessons, start=1): # create labels for each lesson in the table
        for column, value in enumerate(lesson):
            label = ctk.CTkLabel(
                parent,
                text=value,
                font=ctk.CTkFont(size=12),
                fg_color="#292929" if row % 2 == 0 else "#383838",
                corner_radius=5
            )
            label.grid(
                row=row,
                column=column,
                padx=5,
                pady=3,
                sticky="ew"
            )

    for column in range(len(headers)): # set the column weight to make the table expand evenly
        parent.grid_columnconfigure(column, weight=1)

    if plan_data["class"] != repr(class_name) or plan_data["actions"] != len(root.findall('.//aktion')) or plan_data["lessons"] != len(lessons):
        notify_send(f"Stundenplan für {class_name}", f"{len(lessons)} Vertretungsstunden gefunden.")

    plan_data["class"] = repr(class_name)
    plan_data["actions"] = len(root.findall('.//aktion'))
    plan_data["lessons"] = len(lessons)