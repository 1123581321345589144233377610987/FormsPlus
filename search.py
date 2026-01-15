import google.auth
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import streamlit as st
import pickle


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

def searchMatching(service, query, type):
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

@st.fragment
def fragment(service,names,sheetNames,selectedSheets):
    sheets=[]
    selectedSheets=[]
    if(st.session_state.selecting):
        advanced=st.toggle(label="Advanced")
        selectedForms=st.multiselect("Select forms for this group", names, default=None)
        st.session_state.selectedForms=selectedForms

        for form in selectedForms:
            st.write(form)
            query=f"{form} (Responses)"
            sheet=searchMatching(service, query, 's')
            if(len(sheet)==1):
                sheet=sheet[0]
                st.write(f"{sheet['name']}")
                #sheets.append(sheet)
                #if(sheet not in st.session_state.sheets):
                 #   st.session_state.sheets.append(sheet)
            elif(len(sheet)>1):
                st.write("multiple sheets found")
                for s in sheet:
                    st.write(f"{s['name']}")
            else:
                st.write("no matching sheet found")

        if(advanced):
            st.session_state.selectedSheets=st.multiselect("Select sheets for this group", sheetNames, default=None)
        next=st.button(label="Next")
        if(next):
            st.session_state.selecting=False
            st.rerun(scope='fragment')
    else:
        for form in st.session_state.selectedForms:
            st.write(form)
            query=f"{form} (Responses)"
            sheet=searchMatching(service, query, 's')
            if(len(sheet)==1):
                sheet=sheet[0]
                sheets.append(sheet)
                if(sheet not in st.session_state.sheets):
                    st.session_state.sheets.append(sheet)


        for i in st.session_state.selectedSheets:
            print(i)
            results=searchMatching(service,i,'s')
            sheets.append(results[0])
            #st.session_state.sheets.append(results[0])
        file=open("sheets.pkl", "wb")
        #testing
        #st.write("HERE")
        #st.write(sheets)
        #st.write(st.session_state.sheets)
        pickle.dump(sheets, file)
        file.close()
        return

def makeGroup(service):
    st.session_state.sheets=[]
    selectedSheets=[]
    sheets=[]
    forms = searchAll(service, 'f')
    names=[]
    for form in forms:
        if(form["capabilities"]["canEdit"]):
            names.append(form['name'])
    
    sheetNames=[]
    allSheets=searchAll(service,'s')
    for sheet in allSheets:
        sheetNames.append(sheet['name'])

    fragment(service,names,sheetNames, selectedSheets)
    file=open("sheets.pkl", "rb")
    sheets=pickle.load(file)
    #sheets=st.session_state.sheets
    file.close()
    #testing
    #st.write(sheets)
    return sheets

def makeKeys(sheets):
    print("heyy")
