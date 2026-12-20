# Mirage interview cheat sheet

Read `HOW-IT-WORKS.md` first. Don't memorise these answers word for word; understand them and say them your way.

## The 30-second pitch
> "Mirage detects when someone's spending behaviour looks like they're being pulled into financial harm, like gambling
> escalation, impulsive bursts, or patterns typical of scam victims. It turns each user's transactions into 16
> behavioural features, scores them with an Isolation Forest for anomalies and an XGBoost classifier for risk, and
> explains every score with SHAP in plain language. It's a full-stack app (React, FastAPI, PostgreSQL, WebSockets)
> with a live dashboard. It's a prototype on simulated data, built to show the full pipeline end to end."

---

## Likely questions

**1. What problem does it solve?**
Banks catch fraud *against* a customer, but rarely notice when the customer is being harmed by their *own* behaviour
(addiction, panic trading) or manipulated into paying a scammer. Mirage looks at behaviour patterns over time to
spot that early.

**2. Where does the data come from?**
It's simulated. Five personas (normal, impulsive, gambler, emotional trader, scam victim) generate transactions with
different amounts, categories and timing. Real bank data isn't available to students, and it's very sensitive. With
real data I'd need consent, anonymisation, and labels from confirmed cases.

**3. Why two models?**
They answer different questions. Isolation Forest is *unsupervised*: it finds behaviour that's unusual, even types we
never labelled. XGBoost is *supervised*: it recognises patterns that match known risky behaviour. Unusual isn't always
risky, and risky isn't always unusual, so combining them is more robust.

**4. Explain Isolation Forest simply.**
It isolates each user with random splits on the features. Outliers get isolated in very few splits; normal users need
many. Fewer splits means more anomalous.

**5. Why XGBoost?**
It's strong on tabular data like these 16 numeric features, handles non-linear patterns and feature interactions, is
fast, and works with exact SHAP explanations for trees.

**6. What accuracy did you get?**
About 100% on the synthetic data, and I'd say clearly that this is **not** a meaningful number: the simulated groups
are too easy to separate. The honest evaluation would be on real labelled data, using precision and recall on alerts,
because false alarms annoy customers and missed cases cause harm.

**7. What is SHAP and why does it matter here?**
SHAP splits a single prediction into each feature's contribution. In finance you must explain *why* someone was
flagged, to the customer and to regulators, so a risk score without a reason isn't usable.

**8. What are the 16 features? Pick a few.**
Average/max amount and variability, 7- and 30-day counts, velocity, late-night/weekend/gambling/crypto shares, bursts,
escalations, share of unusually large payments, peak-hour risk, category diversity. Gambling share and late-night
activity are the most intuitive.

**9. How is the overall score calculated?**
A weighted blend: XGBoost probability 30%, anomaly 25%, a combined behavioural score 20%, impulsiveness 15%,
gambling risk 10%. Thresholds at 0.25, 0.5 and 0.75 give low, medium, high and critical. The weights are expert
choices; with real data I'd learn or tune them.

**10. Tell me about a bug you found.**
The anomaly score was 100% for every user. Isolation Forest's raw score is always negative, but the formula assumed
values up to 0.5, so everything was clipped to 1. Even calm users showed "medium" risk. I fixed it by using the model's
own decision threshold with a logistic curve, and added a regression test. I also found that `xgboost` was missing
from the server's requirements, so production had silently fallen back to a different model. *(This is a great
answer: it shows you test your own work.)*

**11. How does the live dashboard work?**
FastAPI keeps WebSocket connections open. When a transaction is scored, the backend pushes the new scores and any
alert to that user's connection (and to admins). Redux stores the events and the React charts redraw instantly.

**12. How is it secured?**
Passwords are hashed with bcrypt. Logins return a JWT token that every request must carry, and admin routes check an
admin flag. The secret key comes from an environment variable, never the code.

**13. How would you scale it?**
Move scoring to a background worker or queue (e.g. Redis/Celery) so the API stays fast, store features
incrementally instead of recomputing, run several backend instances behind a load balancer, and use Redis pub/sub so
WebSocket messages reach users on any instance.

**14. What would you do next?**
Real (consented, anonymised) data; a time-based train/test split; precision/recall and a confusion matrix; retraining
over time as behaviour drifts; and user-facing nudges ("you've spent 3× your usual on betting this week") instead of
only alerts.

**15. What was the hardest part?**
Pick something real for you. Good candidates: getting WebSockets to update the dashboard reliably, deploying the
backend and frontend separately (CORS, environment variables, a cold-starting free server), or debugging the anomaly
score.

---

## Words to use correctly

- **Supervised** learning uses labelled examples (XGBoost). **Unsupervised** finds structure without labels (Isolation Forest).
- **Feature**: one number describing behaviour (e.g. late-night share).
- **Precision**: of the users we flagged, how many were really at risk. **Recall**: of the users really at risk, how many we flagged.
- **Overfitting**: a model memorises its training data and fails on new data.
- **Prototype on simulated data**: say this confidently. It's honest and normal for a student project.

## Suggested resume line (honest version)
> **Mirage** · Behavioral Financial Risk Detection Platform · Python, FastAPI, React, XGBoost, PostgreSQL, Docker | Live demo | GitHub
> - Built a full-stack prototype that scores simulated transaction behaviour for financial-manipulation risk
>   (gambling escalation, impulsive bursts, late-night high-value activity, scam susceptibility) using Isolation Forest
>   anomaly detection and an XGBoost classifier, with per-user SHAP explanations.
> - Streamed transactions from 5 behavioural personas over WebSockets to a React dashboard with live risk gauges and
>   severity-graded alerts; FastAPI, PostgreSQL, JWT auth, Docker Compose.
