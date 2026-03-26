from datetime import date
from flask import Flask, abort, render_template, redirect, url_for, flash
from flask_bootstrap import Bootstrap5
from flask_ckeditor import CKEditor
from flask_gravatar import Gravatar
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Text
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
# Import your forms from the forms.py
from forms import CreatePostForm, RegisterForm, LoginForm, CommentForm
from functools import wraps
from flask import abort
from flask_gravatar import Gravatar
from flask import request, redirect, url_for
from flask_login import current_user
from flask import render_template
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from flask import render_template
import requests

app = Flask(__name__)

app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
ckeditor = CKEditor(app)
Bootstrap5(app)

# Configure Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)


# CREATE DATABASE
class Base(DeclarativeBase):
    pass


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///posts.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)

date_created = db.Column(db.Date, default=date.today)

# For adding profile images to the comment section
gravatar = Gravatar(app,
                    size=100,
                    rating='g',
                    default='retro',
                    force_default=False,
                    force_lower=False,
                    use_ssl=False,
                    base_url=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(100))
    posts = relationship("BlogPost", back_populates="author")
    comments = relationship("Comment", back_populates="comment_author")
    messages = db.relationship("Message", backref="user", lazy=True)


class BlogPost(db.Model):
    __tablename__ = "blog_posts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    author_id: Mapped[int] = mapped_column(Integer, db.ForeignKey("users.id"))
    author = relationship("User", back_populates="posts")
    title: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    subtitle: Mapped[str] = mapped_column(String(250), nullable=False)
    date: Mapped[str] = mapped_column(String(250), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    img_url: Mapped[str] = mapped_column(String(250), nullable=False)

    # ***************Parent Relationship*************#
    comments = relationship("Comment", back_populates="parent_post")


class Comment(db.Model):
    __tablename__ = "comments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    author_id: Mapped[int] = mapped_column(Integer, db.ForeignKey("users.id"))
    comment_author = relationship("User", back_populates="comments")

    # ***************Child Relationship*************#
    post_id: Mapped[int] = mapped_column(Integer, db.ForeignKey("blog_posts.id"))
    parent_post = relationship("BlogPost", back_populates="comments")
    text: Mapped[str] = mapped_column(Text, nullable=False)


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    # phone = db.Column(db.String(50), nullable=True)
    message = db.Column(db.Text, nullable=False)
    date_created = db.Column(db.Date, default=date.today)


with app.app_context():
    db.create_all()


def admin_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # If id is not 1 then return abort with 403 error
        if current_user.id != 1:
            return abort(403)
        # Otherwise continue with the route function
        return f(*args, **kwargs)

    return decorated_function

"""-----------------"""
with app.app_context():
    db.create_all()


def admin_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.id != 1:
            return abort(403)
        return f(*args, **kwargs)
    return decorated_function


africa_countries = [
    "Algeria", "Angola", "Benin", "Botswana", "Burkina Faso",
    "Burundi", "Cameroon", "Cape Verde", "Central African Republic",
    "Chad", "Comoros", "Congo, Dem. Rep.", "Congo, Rep.",
    "Cote d'Ivoire", "Djibouti", "Egypt", "Equatorial Guinea",
    "Eritrea", "Eswatini", "Ethiopia", "Gabon", "Gambia",
    "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho",
    "Liberia", "Libya", "Madagascar", "Malawi", "Mali",
    "Mauritania", "Mauritius", "Morocco", "Mozambique",
    "Namibia", "Niger", "Nigeria", "Rwanda", "Sao Tome and Principe",
    "Senegal", "Seychelles", "Sierra Leone", "Somalia",
    "South Africa", "South Sudan", "Sudan", "Tanzania",
    "Togo", "Tunisia", "Uganda", "Zambia", "Zimbabwe"
]

asia_countries = [
    "Afghanistan", "Armenia", "Azerbaijan", "Bahrain", "Bangladesh",
    "Bhutan", "Brunei Darussalam", "Cambodia", "China", "Cyprus",
    "Georgia", "India", "Indonesia", "Iran, Islamic Rep.", "Iraq",
    "Israel", "Japan", "Jordan", "Kazakhstan", "Korea, Dem. People’s Rep.",
    "Korea, Rep.", "Kuwait", "Kyrgyz Republic", "Lao PDR", "Lebanon",
    "Malaysia", "Maldives", "Mongolia", "Myanmar", "Nepal", "Oman",
    "Pakistan", "Philippines", "Qatar", "Saudi Arabia", "Singapore",
    "Sri Lanka", "Syrian Arab Republic", "Tajikistan", "Thailand",
    "Timor-Leste", "Turkiye", "Turkmenistan", "United Arab Emirates",
    "Uzbekistan", "Viet Nam", "West Bank and Gaza", "Yemen, Rep."
]

europe_countries = [
    "Albania", "Andorra", "Austria", "Belarus", "Belgium",
    "Bosnia and Herzegovina", "Bulgaria", "Croatia", "Czechia",
    "Denmark", "Estonia", "Finland", "France", "Germany",
    "Greece", "Hungary", "Iceland", "Ireland", "Italy",
    "Kosovo", "Latvia", "Liechtenstein", "Lithuania", "Luxembourg",
    "Malta", "Moldova", "Monaco", "Montenegro", "Netherlands",
    "North Macedonia", "Norway", "Poland", "Portugal", "Romania",
    "San Marino", "Serbia", "Slovak Republic", "Slovenia", "Spain",
    "Sweden", "Switzerland", "Ukraine", "United Kingdom"
]

americas_countries = [
    "Antigua and Barbuda", "Argentina", "Bahamas", "Barbados",
    "Belize", "Bolivia", "Brazil", "Canada", "Chile", "Colombia",
    "Costa Rica", "Cuba", "Dominica", "Dominican Republic",
    "Ecuador", "El Salvador", "Grenada", "Guatemala", "Guyana",
    "Haiti", "Honduras", "Jamaica", "Mexico", "Nicaragua",
    "Panama", "Paraguay", "Peru", "St. Kitts and Nevis",
    "St. Lucia", "St. Vincent and the Grenadines",
    "Suriname", "Trinidad and Tobago", "United States", "Uruguay",
    "Venezuela, RB"
]

oceania_countries = [
    "Australia", "Fiji", "Kiribati", "Marshall Islands",
    "Micronesia, Fed. Sts.", "Nauru", "New Zealand",
    "Palau", "Papua New Guinea", "Samoa",
    "Solomon Islands", "Tonga", "Tuvalu", "Vanuatu"
]

def get_life_expectancy_data():
    url = "https://api.worldbank.org/v2/country/all/indicator/SP.DYN.LE00.IN?format=json&per_page=20000"

    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    records = data[1]

    rows = []
    for item in records:
        rows.append({
            "country": item["country"]["value"],
            "iso3": item["countryiso3code"],
            "year": int(item["date"]) if item["date"] else None,
            "lifeExp": item["value"]
        })

    df = pd.DataFrame(rows)
    df = df.dropna(subset=["lifeExp", "year"])
    df = df[df["iso3"] != ""]

    df["Data_Quality"] = "Clean"
    df.loc[df["lifeExp"] <= 20, "Data_Quality"] = "Not_Clean"


    return df


def get_continent(country):
    if country in africa_countries:
        return "Africa"
    elif country in asia_countries:
        return "Asia"
    elif country in europe_countries:
        return "Europe"
    elif country in americas_countries:
        return "Americas"
    elif country in oceania_countries:
        return "Oceania"
    else:
        return None
"""-----------------"""


# TODOcomplete: Use Werkzeug to hash the user's password when creating a new user.
@app.route('/register', methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():

        # Check if user email is already present in the database.

        result = db.session.execute(db.select(User).where(User.email == form.email.data))
        user = result.scalar()
        if user:
            # user already exist
            flash("You've already signed up with that email, log in instead!")
            return redirect(url_for('login'))
        # setup hash
        hash_and_salted_password = generate_password_hash(
            form.password.data,
            method='pbkdf2:sha256',
            salt_length=8)
        # create new user and assign hash to it
        new_user = User(
            email=form.email.data,
            name=form.name.data,
            password=hash_and_salted_password, )
        db.session.add(new_user)
        db.session.commit()
        # This line will authenticate the user with Flask-Login
        login_user(new_user)
        return redirect(url_for('get_all_posts'))

    return render_template("register.html", form=form, current_user=current_user)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route('/login', methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        # email = form.email.data
        password = form.password.data
        result = db.session.execute(db.select(User).where(User.email == form.email.data))
        user = result.scalar()
        # if email doesn't exist
        if not user:
            flash("That email does not exist, please try again.")
            return redirect(url_for('login'))
        # password incorrect
        elif not check_password_hash(user.password, password):
            flash('Login Unsuccessful. Please check your password.')
            return redirect(url_for('login'))
        # else all is good and confirmed.  Log user in.
        else:
            login_user(user)
            return redirect(url_for('get_all_posts'))
    return render_template("login.html", form=form, current_user=current_user)


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('get_all_posts'))


@app.route('/')
def get_all_posts():
    result = db.session.execute(
        db.select(BlogPost).order_by(BlogPost.date.desc())
    )
    posts = result.scalars().all()
    return render_template("index.html", all_posts=posts, current_user=current_user)


# Allow logged-in users to comment on posts
@app.route("/post/<int:post_id>", methods=["GET", "POST"])
def show_post(post_id):
    requested_post = db.get_or_404(BlogPost, post_id)
    comment_form = CommentForm()

    if comment_form.validate_on_submit():
        new_comment = Comment(
            text=comment_form.comment_text.data,
            comment_author=current_user,
            parent_post=requested_post
        )
        db.session.add(new_comment)
        db.session.commit()
        return redirect(url_for("show_post", post_id=post_id))

    return render_template("post.html", post=requested_post, current_user=current_user, form=comment_form)


# Use a decorator so only an admin user can create a new post
@app.route("/new-post", methods=["GET", "POST"])
@admin_only
def add_new_post():
    form = CreatePostForm()
    if form.validate_on_submit():
        new_post = BlogPost(
            title=form.title.data,
            subtitle=form.subtitle.data,
            body=form.body.data,
            img_url=form.img_url.data,
            author=current_user,
            date=date.today().strftime("%B %d, %Y")
        )
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for("get_all_posts"))
    return render_template("make-post.html", form=form, current_user=current_user)


# Use a decorator so only an admin user can edit a post
@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
@admin_only
def edit_post(post_id):
    post = db.get_or_404(BlogPost, post_id)
    edit_form = CreatePostForm(
        title=post.title,
        subtitle=post.subtitle,
        img_url=post.img_url,
        author=post.author,
        body=post.body
    )
    if edit_form.validate_on_submit():
        post.title = edit_form.title.data
        post.subtitle = edit_form.subtitle.data
        post.img_url = edit_form.img_url.data
        post.author = current_user
        post.body = edit_form.body.data
        db.session.commit()
        return redirect(url_for("show_post", post_id=post.id))
    return render_template("make-post.html", form=edit_form, is_edit=True, current_user=current_user)


# TODO: Use a decorator so only an admin user can delete a post
@app.route("/delete/<int:post_id>")
@admin_only
def delete_post(post_id):
    post_to_delete = db.get_or_404(BlogPost, post_id)
    db.session.delete(post_to_delete)
    db.session.commit()
    return redirect(url_for('get_all_posts'))


@app.route("/about")
def about():
    return render_template("about.html", current_user=current_user)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        new_message = Message(
            user_id=current_user.id if current_user.is_authenticated else None,
            name=request.form.get("name"),
            email=request.form.get("email"),
            # phone=request.form.get("phone"),
            message=request.form.get("message")
        )

        db.session.add(new_message)
        db.session.commit()

        flash("Message sent successfully!")
        return redirect(url_for("contact"))

    return render_template("contact.html", current_user=current_user)


@app.route("/resume")
def resume():
    return render_template("resume.html", current_user=current_user)


@app.route("/messages")
def messages():
    all_messages = db.session.execute(db.select(Message)).scalars().all()
    return render_template("messages.html", messages=all_messages)


@app.route("/messages")
@admin_only
def view_messages():
    all_messages = db.session.execute(db.select(Message)).scalars().all()
    return render_template("messages.html", messages=all_messages)

@app.route("/insights")
def insights():
    df = get_life_expectancy_data()

    mode = request.args.get("mode", "Data")

    if mode == "Data_Clean":
        active_df = df[df["Data_Quality"] == "Clean"].copy()
        label = "Data_Clean"
        subtitle = "Cleaned Data (After Cleansing)"
    else:
        active_df = df.copy()
        label = "Data"
        subtitle = "Raw Data (Before Cleansing)"

    active_df["continent"] = active_df["country"].apply(get_continent)
    active_df = active_df[active_df["continent"].notna()]

    fig = px.line(
        active_df,
        x="year",
        y="lifeExp",
        color="continent",
        line_group="country",
        hover_name="country",
        line_shape="spline",
        render_mode="svg",
        color_discrete_map={
            "Asia": "red",
            "Europe": "green",
            "Africa": "orange",
            "Americas": "blue",
            "Oceania": "purple"
        }
    )

    fig.update_xaxes(constrain='domain')
    fig.update_yaxes(constrain='domain')

    fig.update_traces(opacity=0.25)

    fig.for_each_trace(lambda trace: trace.update(
        opacity=1,
        line=dict(width=4, color="red")
    ) if "Cambodia" in trace.hovertemplate else ())

    fig.update_layout(showlegend=False)

    plot_div = fig.to_html(full_html=False, config={"responsive": True})

    return render_template(
        "insights.html",
        plot_div=plot_div,
        label=label,
        mode=mode,
        subtitle=subtitle
    )

if __name__ == "__main__":
    app.run(debug=True, port=5002)
