from search import makeGroup
from view import view
from auth import get_service
import streamlit as st
import pickle

def main():
    service = get_service()
    file=open("groups.pkl", "rb")
    groups=pickle.load(file)

    if "addingGroup" not in st.session_state:
        st.session_state.addingGroup=False
    if "viewingGroup" not in st.session_state:
        st.session_state.viewingGroup=True
    if "deletingGroups" not in st.session_state:
        st.session_state.deletingGroups=False
    
    selected=None
    delete=st.button(label="Delete Selected Group")
    st.write("Select a group from the list below or make a new one!")
    selected = st.radio("Available groups", groups, )

    if(delete):
        st.session_state.deletingGroups=True
    if(st.session_state.deletingGroups):
        del groups[selected]
        st.session_state.deletingGroups=False
        

    newGroup=st.button(label="Add Group", icon="➕")
    if(newGroup):
        st.session_state.addingGroup=True

    if(st.session_state.addingGroup):
        name= st.text_input(label="Name of new group: ", max_chars=42)
        value = makeGroup(service)
        submit=st.button("Submit")
        if(submit):
            groups[name]=value
            st.session_state.addingGroup=False

    #code to view selected
    if(st.session_state.viewingGroup):
        view(service, selected, groups[selected])

    file=open("groups.pkl", "wb")
    pickle.dump(groups,file)
        


if __name__ == "__main__":
    main()
