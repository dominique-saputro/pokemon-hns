import streamlit as st

st.set_page_config(
    page_title="Hello!!",
    page_icon="👋",
)

st.write("# Welcome to Pokemon Heart and Soul Guide! 👋")

st.sidebar.success("Select a page above.")

st.markdown(
    """
    This project was made purely for non-profit personal use.  
    All data is credited to the cerator of the game, lildill01 and the developer team.  
    
    ## **👈 Select a page from the sidebar** to look through the documentation
    ### Want to learn more?
    - Download [the game](https://www.pokeharbor.com/2025/09/pokemon-heart-soul)
    - Look through the oficial [documentation](https://www.mediafire.com/folder/dec8zvnifox5z/Heart_%26_Soul_Documentation)
    - Ask a question in our [discord community](https://discord.gg/KmuvXJrS9M)
    
    ## Warning!
    Learnset might take a few seconds to load
"""
)