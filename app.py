from search import makeGroup
from view import view
from auth import get_service
import streamlit as st
import pickle
import os

def main():
    service = get_service()
    try:
        file=open("groups.pkl", "rb")
        groups=pickle.load(file)
    except:
        groups={}
        file=open("groups.pkl", "wb")
        pickle.dump(groups,file)
        file=open("groups.pkl", "rb")
        groups=pickle.load(file)

    if "addingGroup" not in st.session_state:
        st.session_state.addingGroup=False
    if "viewingGroup" not in st.session_state:
        st.session_state.viewingGroup=True
    if "selecting" not in st.session_state:
        st.session_state.selecting=False
    if "sheets" not in st.session_state:
        st.session_state.sheets=[]
    if "selectedForms" not in st.session_state:
        st.session_state.selectedForms=[]
    if "selectedSheets" not in st.session_state:
        st.session_state.selectedSheets=[]
    
    selected=None
    delete=st.button(label="Delete Selected Group")
    st.write("Select a group from the list below or make a new one!")
    selected = st.radio("Available groups", groups, )
    if(delete and selected!=None):
        if(os.path.exists("".join(["group_files/",selected,".csv"]))):
            os.remove("".join(["group_files/",selected,".csv"]))
        del groups[selected]
        file=open("groups.pkl", "wb")
        pickle.dump(groups,file)
        st.rerun()

    if(selected==None):
        st.session_state.addingGroup=True
        st.session_state.viewingGroup=False

        
    newGroup=st.button(label="Add Group", icon="➕")
    #code to view selected
    if(st.session_state.viewingGroup):
        view(service, selected, groups[selected])

    if(newGroup):
        st.session_state.addingGroup=True

    if(st.session_state.addingGroup):
        st.session_state.viewingGroup=False
        st.session_state.selecting=True
        name= st.text_input(label="Name of new group: ", max_chars=42)
        value = makeGroup(service)
        submit=st.button("Submit")
        if(submit):
            groups[name]=value
            file=open("groups.pkl", "wb")
            pickle.dump(groups,file)
            st.session_state.addingGroup=False
            st.session_state.viewingGroup=True
            st.rerun()

    file=open("groups.pkl", "wb")
    pickle.dump(groups,file)
        


if __name__ == "__main__":
    main()
