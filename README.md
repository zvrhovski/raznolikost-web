# Provjera raznolikosti kultura / uporabe zemljišta (Streamlit)

Ova web aplikacija provjerava uvjete raznolikosti kultura/vrsta uporabe prema pravilima:
- do 10 ha: min 2 vrste, glavna <= 75%
- 10–30 ha: min 3 vrste, glavna <= 60%, dvije glavne <= 95%
- >30 ha: min 4 vrste, glavna <= 60%, tri glavne <= 90%
- dodatno (opcionalno): Natura 2000 pašnjak <= 75% i min 2 vrste

## Lokalno pokretanje

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)

1) Uploadaj ovaj projekt na GitHub (public repo)  
2) Na Streamlit Community Cloud odaberi repo i `app.py` kao entrypoint
