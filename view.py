import pandas as pd
from googleapiclient.discovery import build
import streamlit as st
from googleapiclient.http import MediaIoBaseDownload
import io
def makePraiseList(people, personShameList):
    praiseList=[]
    for i in people:
        i=" ".join(i)
        if i not in personShameList:
            praiseList.append(i)
    return praiseList

def writeList(people, type):
    title="default"
    match type:
        case "praise":
            title="List of Praise"
        case "all":
            title="People Found"
    st.title(title)

    for i in people:
        if(isinstance(i, (list,tuple))):
            i=" ".join(i)
        st.write(i)

def makeShameList(merged, newcol, group, key):
    shameList={}
    for i in group:
        shameList[i["name"]]=[]
        if(newcol[i["name"]]):
            for _, j in merged.iterrows():
                if j[i["name"]]==False:
                    name=[]
                    for k in key:
                        name.append(j[k])
                    shameList[i["name"]].append(" ".join(name))
        else:
            file=pd.read_csv("".join(["single_files/",i["name"],".csv"]))
            people = merged.index.unique().tolist()
            for j in people:
                if(not((file[key] == j).all(axis=1).any())):
                    shameList[i["name"]].append(" ".join(name))

    return shameList

def makePersonShameList(formList):
    shameList={}
    for i in formList:
        for j in formList[i]:
            if j not in shameList:
                shameList[j]=[]
            shameList[j].append(i)
    return shameList

def writeShame(shameList, type):
    st.title("The List of Shame")
    match type:
        case "form":
            for i in shameList:
                bolded="".join(["**",i,"**"])
                st.write(bolded)
                for j in shameList[i]:
                    st.write(j)
                st.write("\n")
        case "person":
            for i in shameList:
                line=[i," ("]
                j=0
                while j<len(shameList[i]):
                    miniList=shameList[i]
                    line.append(miniList[j])
                    if(j != len(shameList[i])-1):
                        line.append(", ")
                    j+=1
                line.append(")")
                line="".join(line)
                st.write(line)

def load(service, name, group, key):
    merged=pd.DataFrame()
    merged[key]=None
    newcol={}
    for i in group:
        newcol[i["name"]]=False
        request=service.files().export_media(fileId=i["id"], mimeType='text/csv')
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)

        done = False
        while not done:
            status, done = downloader.next_chunk()
        fh.seek(0)
        file=pd.read_csv(fh)
        file.set_index(key, inplace=True)

        cols=list(file)
        if(i["name"] not in cols):
            file[i["name"]]=True
            newcol[i["name"]]=True
        else:
            file.to_csv("".join(["single_files/",i["name"],".csv"]))
        if("Timestamp" in cols):
            file["".join(["timestamp_",i["name"]])]=file["Timestamp"]
            file.drop("Timestamp",axis=1,inplace=True)
        #testing
        #st.write(list(file))

        merged=merged.merge(file, on=key, how='outer')
    for i in group:
        if(newcol[i["name"]]==True):
            merged[i["name"]].fillna(False, inplace=True)
    merged.to_csv("".join(["group_files/",name,".csv"]))
    csv=merged.to_csv(index=False)

    result=[]
    result.append(newcol)
    result.append(merged)
    result.append(csv)
    return result

def display(merged):
    st.dataframe(data=merged)

@st.fragment
def fragment(people,formList,personList,praiseList,merged):
    selected=st.segmented_control(label=" ",options=["Shame (By Form)", "Shame (By Person)", "Praise", "All", "View Table"], default="Shame (By Form)")
    match selected:
        case "Shame (By Form)":
            writeShame(formList,"form")
        case "Shame (By Person)":
            writeShame(personList,"person")
        case "Praise":
            writeList(praiseList,"praise")
        case "All":
            writeList(people, "all")
        case "View Table":
            display(merged)


def view(service, name, group):
    key=["First Name", "Last Name"]
    result=load(service, name, group, key)
    newcol=result[0]
    merged=result[1]
    csv=result[2]
    st.download_button(label="Download Table", data=csv, file_name="".join([name,".csv"]), mime="text/csv",on_click="ignore")
    indexed=merged.set_index(key)
    people = indexed.index.unique().tolist()
    formList=makeShameList(merged,newcol, group, key)
    personList=makePersonShameList(formList)
    praiseList=makePraiseList(people,personList)
    fragment(people,formList,personList,praiseList,merged)