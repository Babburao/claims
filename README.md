# Claimwise

Shows FMCG distributors how much money is stuck with brands: unpaid claims, short payments and stock that isn't selling.

## Files
- `app.py` - the 4 screens (home, upload, check, result)
- `engine.py` - reads messy Excel/CSV/Tally files and does the maths
- `texts.py` - every word in English, Hinglish and Hindi. Change the app name and your WhatsApp number at the top.
- `.streamlit/config.toml` - colours and settings
- `samples/` - demo file used by "See a demo", plus test files

## Run on your computer
    pip install -r requirements.txt
    streamlit run app.py
