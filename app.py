import os
from flask import Flask, request, redirect, url_for, render_template_string, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "ma_cle_secrete_2026"

# --- Configuration PostgreSQL ---
# Render fournit automatiquement DATABASE_URL
database_url = os.environ.get('DATABASE_URL')
if database_url and database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== MODÈLES ====================

class Annee(db.Model):
    __tablename__ = 'annees'
    id = db.Column(db.Integer, primary_key=True)
    libelle = db.Column(db.String(20), unique=True, nullable=False)
    
class Classe(db.Model):
    __tablename__ = 'classes'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)
    annee_id = db.Column(db.Integer, db.ForeignKey('annees.id', ondelete='CASCADE'), nullable=False)
    annee = db.relationship('Annee', backref='classes')

class Discipline(db.Model):
    __tablename__ = 'disciplines'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True, nullable=False)

class Eleve(db.Model):
    __tablename__ = 'eleves'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)
    prenom = db.Column(db.String(50), nullable=False)
    classe_id = db.Column(db.Integer, db.ForeignKey('classes.id', ondelete='CASCADE'), nullable=False)
    classe = db.relationship('Classe', backref='eleves')

class Trimestre(db.Model):
    __tablename__ = 'trimestres'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(20), nullable=False)
    annee_id = db.Column(db.Integer, db.ForeignKey('annees.id', ondelete='CASCADE'), nullable=False)
    annee = db.relationship('Annee', backref='trimestres')

# ==================== TEMPLATE DE BASE ====================

BASE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Gestion Lycée</title>
    <style>
        body { font-family: Arial; margin: 20px; background: #f4f4f4; }
        .container { max-width: 1200px; margin: auto; background: white; padding: 20px; border-radius: 8px; }
        h1 { color: #333; }
        nav { margin: 20px 0; }
        nav a { margin-right: 15px; text-decoration: none; color: #2a7; font-weight: bold; }
        .card { background: #fff; padding: 15px; margin: 15px 0; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .btn { background: #28a745; color: white; padding: 8px 16px; border: none; border-radius: 4px; cursor: pointer; }
        .btn-danger { background: #dc3545; }
        .btn-sm { padding: 4px 10px; font-size: 12px; }
        input, select { padding: 8px; margin: 5px; border: 1px solid #ddd; border-radius: 4px; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background: #f2f2f2; }
        .form-grid { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
        .alert { background: #d4edda; padding: 10px; border-radius: 4px; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📚 Gestion du Lycée</h1>
        <nav>
            <a href="{{ url_for('index') }}">Accueil</a>
            <a href="{{ url_for('annees') }}">Années</a>
            <a href="{{ url_for('classes') }}">Classes</a>
            <a href="{{ url_for('disciplines') }}">Disciplines</a>
            <a href="{{ url_for('eleves') }}">Élèves</a>
            <a href="{{ url_for('trimestres') }}">Trimestres</a>
        </nav>
        <hr>
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                <div class="alert">{{ messages[0] }}</div>
            {% endif %}
        {% endwith %}
        {% block content %}{% endblock %}
    </div>
</body>
</html>
"""

def render_page(content, **kwargs):
    full = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', content)
    return render_template_string(full, **kwargs)

# ==================== ROUTES ====================

@app.route('/')
def index():
    return render_page("""
        <div class="card">
            <h2>Bienvenue !</h2>
            <p>Utilisez le menu ci-dessus pour gérer votre établissement.</p>
        </div>
    """)

# --- ANNÉES ---
@app.route('/annees', methods=['GET', 'POST'])
def annees():
    if request.method == 'POST':
        libelle = request.form.get('libelle')
        if libelle:
            db.session.add(Annee(libelle=libelle))
            db.session.commit()
            flash('Année ajoutée.')
        return redirect(url_for('annees'))
    
    annees = Annee.query.all()
    content = """
        <div class="card">
            <h2>Années scolaires</h2>
            <form method="post" class="form-grid">
                <input type="text" name="libelle" placeholder="Ex: 2024-2025" required>
                <button type="submit" class="btn">Ajouter</button>
            </form>
            <table>
                <tr><th>Année</th><th>Action</th></tr>
                {% for a in annees %}
                <tr>
                    <td>{{ a.libelle }}</td>
                    <td>
                        <a href="{{ url_for('supprimer_annee', id=a.id) }}" class="btn btn-danger btn-sm" onclick="return confirm('Confirmer ?')">Supprimer</a>
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>
    """
    return render_page(content, annees=annees)

@app.route('/annee/supprimer/<int:id>')
def supprimer_annee(id):
    annee = Annee.query.get_or_404(id)
    db.session.delete(annee)
    db.session.commit()
    flash('Année supprimée.')
    return redirect(url_for('annees'))

# --- CLASSES ---
@app.route('/classes', methods=['GET', 'POST'])
def classes():
    if request.method == 'POST':
        nom = request.form.get('nom')
        annee_id = request.form.get('annee_id')
        if nom and annee_id:
            db.session.add(Classe(nom=nom, annee_id=annee_id))
            db.session.commit()
            flash('Classe ajoutée.')
        return redirect(url_for('classes'))
    
    annees = Annee.query.all()
    classes = Classe.query.all()
    content = """
        <div class="card">
            <h2>Classes</h2>
            <form method="post" class="form-grid">
                <input type="text" name="nom" placeholder="Ex: 3ème A" required>
                <select name="annee_id" required>
                    <option value="">Année</option>
                    {% for a in annees %}
                        <option value="{{ a.id }}">{{ a.libelle }}</option>
                    {% endfor %}
                </select>
                <button type="submit" class="btn">Ajouter</button>
            </form>
            <table>
                <tr><th>Classe</th><th>Année</th><th>Action</th></tr>
                {% for c in classes %}
                <tr>
                    <td>{{ c.nom }}</td>
                    <td>{{ c.annee.libelle }}</td>
                    <td>
                        <a href="{{ url_for('supprimer_classe', id=c.id) }}" class="btn btn-danger btn-sm" onclick="return confirm('Confirmer ?')">Supprimer</a>
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>
    """
    return render_page(content, annees=annees, classes=classes)

@app.route('/classe/supprimer/<int:id>')
def supprimer_classe(id):
    classe = Classe.query.get_or_404(id)
    db.session.delete(classe)
    db.session.commit()
    flash('Classe supprimée.')
    return redirect(url_for('classes'))

# --- DISCIPLINES ---
@app.route('/disciplines', methods=['GET', 'POST'])
def disciplines():
    if request.method == 'POST':
        nom = request.form.get('nom')
        if nom:
            db.session.add(Discipline(nom=nom))
            db.session.commit()
            flash('Discipline ajoutée.')
        return redirect(url_for('disciplines'))
    
    disciplines = Discipline.query.all()
    content = """
        <div class="card">
            <h2>Disciplines</h2>
            <form method="post" class="form-grid">
                <input type="text" name="nom" placeholder="Ex: Mathématiques" required>
                <button type="submit" class="btn">Ajouter</button>
            </form>
            <table>
                <tr><th>Discipline</th><th>Action</th></tr>
                {% for d in disciplines %}
                <tr>
                    <td>{{ d.nom }}</td>
                    <td>
                        <a href="{{ url_for('supprimer_discipline', id=d.id) }}" class="btn btn-danger btn-sm" onclick="return confirm('Confirmer ?')">Supprimer</a>
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>
    """
    return render_page(content, disciplines=disciplines)

@app.route('/discipline/supprimer/<int:id>')
def supprimer_discipline(id):
    discipline = Discipline.query.get_or_404(id)
    db.session.delete(discipline)
    db.session.commit()
    flash('Discipline supprimée.')
    return redirect(url_for('disciplines'))

# --- ÉLÈVES ---
@app.route('/eleves', methods=['GET', 'POST'])
def eleves():
    if request.method == 'POST':
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        classe_id = request.form.get('classe_id')
        if nom and prenom and classe_id:
            db.session.add(Eleve(nom=nom, prenom=prenom, classe_id=classe_id))
            db.session.commit()
            flash('Élève ajouté.')
        return redirect(url_for('eleves'))
    
    classes = Classe.query.all()
    eleves = Eleve.query.all()
    content = """
        <div class="card">
            <h2>Élèves</h2>
            <form method="post" class="form-grid">
                <input type="text" name="nom" placeholder="Nom" required>
                <input type="text" name="prenom" placeholder="Prénom" required>
                <select name="classe_id" required>
                    <option value="">Classe</option>
                    {% for c in classes %}
                        <option value="{{ c.id }}">{{ c.nom }}</option>
                    {% endfor %}
                </select>
                <button type="submit" class="btn">Ajouter</button>
            </form>
            <table>
                <tr><th>Nom</th><th>Prénom</th><th>Classe</th><th>Action</th></tr>
                {% for e in eleves %}
                <tr>
                    <td>{{ e.nom }}</td>
                    <td>{{ e.prenom }}</td>
                    <td>{{ e.classe.nom }}</td>
                    <td>
                        <a href="{{ url_for('supprimer_eleve', id=e.id) }}" class="btn btn-danger btn-sm" onclick="return confirm('Confirmer ?')">Supprimer</a>
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>
    """
    return render_page(content, classes=classes, eleves=eleves)

@app.route('/eleve/supprimer/<int:id>')
def supprimer_eleve(id):
    eleve = Eleve.query.get_or_404(id)
    db.session.delete(eleve)
    db.session.commit()
    flash('Élève supprimé.')
    return redirect(url_for('eleves'))

# --- TRIMESTRES ---
@app.route('/trimestres', methods=['GET', 'POST'])
def trimestres():
    if request.method == 'POST':
        nom = request.form.get('nom')
        annee_id = request.form.get('annee_id')
        if nom and annee_id:
            db.session.add(Trimestre(nom=nom, annee_id=annee_id))
            db.session.commit()
            flash('Trimestre ajouté.')
        return redirect(url_for('trimestres'))
    
    annees = Annee.query.all()
    trimestres = Trimestre.query.all()
    content = """
        <div class="card">
            <h2>Trimestres</h2>
            <form method="post" class="form-grid">
                <input type="text" name="nom" placeholder="Ex: T1" required>
                <select name="annee_id" required>
                    <option value="">Année</option>
                    {% for a in annees %}
                        <option value="{{ a.id }}">{{ a.libelle }}</option>
                    {% endfor %}
                </select>
                <button type="submit" class="btn">Ajouter</button>
            </form>
            <table>
                <tr><th>Trimestre</th><th>Année</th><th>Action</th></tr>
                {% for t in trimestres %}
                <tr>
                    <td>{{ t.nom }}</td>
                    <td>{{ t.annee.libelle }}</td>
                    <td>
                        <a href="{{ url_for('supprimer_trimestre', id=t.id) }}" class="btn btn-danger btn-sm" onclick="return confirm('Confirmer ?')">Supprimer</a>
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>
    """
    return render_page(content, annees=annees, trimestres=trimestres)

@app.route('/trimestre/supprimer/<int:id>')
def supprimer_trimestre(id):
    trimestre = Trimestre.query.get_or_404(id)
    db.session.delete(trimestre)
    db.session.commit()
    flash('Trimestre supprimé.')
    return redirect(url_for('trimestres'))

# ==================== LANCEMENT ====================
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ Base de données initialisée avec succès !")
    app.run(debug=True, host='0.0.0.0', port=10000)