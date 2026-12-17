# Grammy Awards Analytics Dashboard

An unofficial educational dashboard built with Streamlit, Pandas, Matplotlib and Seaborn. It covers 10 selected Grammy award categories, 1959–2026.

## Run locally
Extract the project, open its folder in VS Code, then run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Upload the included nominations.csv. Adjust sidebar filters to update charts, explore original/cleaned/filtered datasets and download the filtered CSV.

## Source and attribution
kaitoland (2026), [Grammy Awards: Nominations, Winners & Credits](https://www.kaggle.com/datasets/kaitoland/grammy-awards-nominations-winners-and-credits). Original dataset created from Wikipedia contributors (CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/) and Wikidata (CC0). See sources.md, raw_manifest.csv and EXCLUSIONS.md. The CSV included is unchanged. Exported data is derived by cleaning and filtering. Keep attribution and the CC BY-SA 4.0 license attached when sharing derived data. Banner: original AI-generated gramophone illustration, not an official Grammy image. Not affiliated with the Recording Academy.
