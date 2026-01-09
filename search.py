import google.auth
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


def searchAll(service, type):
    match type:
        case 's':
            type='spreadsheet'
        case 'f':
            type='form'

    results = service.files().list(
        q=f"mimeType='application/vnd.google-apps.{type}' and ""('me' in owners or 'me' in writers)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
        fields="files(id, name, capabilities)"
    ).execute()
    return results.get("files", [])

def searchMatching(service, name, type):
    query=f"{name} (Responses)"
    match type:
        case 's':
            type='spreadsheet'
        case 'f':
            type='form'
    results = service.files().list(
        q=f"mimeType='application/vnd.google-apps.{type}' and name='{query}'",
        fields="files(id, name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True
    ).execute()
    return results.get("files", [])

import streamlit as st

def makeGroup(service):
    sheets=[]
    forms = searchAll(service, 'f')
    names=[]
    for form in forms:
        if(form["capabilities"]["canEdit"]):
            names.append(form['name'])
    selectedForms=st.multiselect("Select forms for this group", names, default=None)

    for form in selectedForms:
        st.write(form)
        sheet=searchMatching(service, form, 's')
        if(len(sheet)==1):
            sheet=sheet[0]
            st.write(f"{sheet['name']}")
            sheets.append(sheet)
        elif(len(sheet)>1):
            st.write("multiple sheets found")
            for s in sheet:
                st.write(f"{s['name']}")
        else:
            st.write("no matching sheet found")
    return sheets
