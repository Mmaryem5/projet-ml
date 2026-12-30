// Adresse de l'API Flask (elle doit être lancée : python app.py)
const URL_API = "http://127.0.0.1:5000/predict";

const CHAMPS_NUMERIQUES = ["age", "years_employed", "annual_income", "credit_score",
  "credit_history_years", "savings_assets", "current_debt", "defaults_on_file",
  "delinquencies_last_2yrs", "derogatory_marks", "loan_amount", "interest_rate"];
const CHAMPS_TEXTE = ["occupation_status", "product_type", "loan_intent"];

const exempleFiable = { age: 40, occupation_status: "Employed", years_employed: 17.2,
  annual_income: 25579, credit_score: 692, credit_history_years: 5.3, savings_assets: 895,
  current_debt: 10820, defaults_on_file: 0, delinquencies_last_2yrs: 0, derogatory_marks: 0,
  product_type: "Credit Card", loan_intent: "Business", loan_amount: 600, interest_rate: 17.02 };

const exempleRisque = { ...exempleFiable, credit_score: 420, current_debt: 19000,
  defaults_on_file: 1, delinquencies_last_2yrs: 4, product_type: "Line of Credit",
  loan_intent: "Debt Consolidation", interest_rate: 22 };

// Remplit le formulaire avec un exemple
function remplir(exemple) {
  for (const champ in exemple) document.getElementById(champ).value = exemple[champ];
  document.getElementById("resultat").className = "cache";
}

// Lit le formulaire et construit l'objet JSON à envoyer
function lireFormulaire() {
  const donnees = {};
  const vides = [];
  for (const champ of CHAMPS_NUMERIQUES) {
    const valeur = document.getElementById(champ).value;
    if (valeur === "") vides.push(champ);
    donnees[champ] = Number(valeur);
  }
  for (const champ of CHAMPS_TEXTE) donnees[champ] = document.getElementById(champ).value;
  return { donnees, vides };
}

// Affiche un message dans la zone de résultat
function afficher(classe, html) {
  const zone = document.getElementById("resultat");
  zone.className = classe;
  zone.innerHTML = html;
}

// Envoie les données à l'API et affiche la réponse
async function predire() {
  const { donnees, vides } = lireFormulaire();
  if (vides.length > 0) {
    afficher("erreur", "⚠️ Veuillez remplir tous les champs. Champs vides : " + vides.join(", "));
    return;
  }

  const bouton = document.getElementById("btn-predire");
  bouton.disabled = true;
  bouton.textContent = "Prédiction en cours…";

  try {
    const reponse = await fetch(URL_API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(donnees),
    });
    const resultat = await reponse.json();

    if (!reponse.ok) {
      const erreurs = resultat.erreurs || [resultat.erreur];
      afficher("erreur", "⚠️ Erreur :<br>" + erreurs.join("<br>"));
      return;
    }

    const pourcentage = Math.round(resultat.probabilite_accord * 100);
    const accorde = resultat.prediction === 1;
    afficher(accorde ? "accorde" : "refuse", `
      <h2>${accorde ? "✅" : "❌"} ${resultat.decision}</h2>
      <p>Probabilité d’accord : <strong>${pourcentage} %</strong></p>
      <div class="jauge"><div style="width:${pourcentage}%; background:${accorde ? "#16a34a" : "#dc2626"}"></div></div>
      <small>Ratio dette/revenu : ${resultat.ratios_calcules.debt_to_income_ratio}
        · Ratio prêt/revenu : ${resultat.ratios_calcules.loan_to_income_ratio}</small>`);
  } catch (e) {
    afficher("erreur", "⚠️ Impossible de contacter l’API. Vérifiez qu’elle est lancée avec <code>python app.py</code>.");
  } finally {
    bouton.disabled = false;
    bouton.textContent = "Prédire";
  }
}

// Pré-remplit le formulaire au chargement de la page
remplir(exempleFiable);
