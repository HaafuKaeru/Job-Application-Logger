from flask import Blueprint, redirect, url_for, render_template, request
from sql import JobListing, DataSet
from forms import AutoEntry, ManualEntry
from web_scraper import LinkedinScraper, IndeedScraper, TotalJobsScraper, ReedScraper, WelcomeToTheJungleScraper
from date_calculator import DateCalculator
from logger import logger
import csv
import datetime as dt


dataset = DataSet()
db = dataset.db
data = Blueprint("data", __name__)


@data.route("/import_csv")
def import_csv():
    filename = "job_applications.csv"
    with open(filename, newline="") as csvfile:
        file_reader = csv.reader(csvfile)
        header = next(file_reader, None)
        for line in file_reader:
            entry = JobListing(
                **{header[i]: line[i] for i in range(len(line))}
            )
            entry.date = dt.datetime.strptime(entry.date, "%d/%m/%Y")
            db.session.add(entry)
            db.session.commit()
    return redirect(url_for("tools"))


@data.route("/tools/database")
def database():
    sort_by = request.args.get("sort_by")
    table = []
    if sort_by == "date":
        table = dataset.sort_by(JobListing.date)
    if sort_by == "company":
        table = dataset.sort_by(JobListing.company)
    if sort_by == "role":
        table = dataset.sort_by(JobListing.role)
    return render_template("database.html", table=table, sort_by=sort_by)


@data.route("/tools/add", methods=['POST'])
def add_auto():
    auto_form = AutoEntry()
    # if auto_form.scrape.data and auto_form.validate():
    #     print("ok this works")
    if auto_form.validate_on_submit():
        print("auto validated")
        link = auto_form.url_auto.data
        if "linkedin" in link:
            page_scraper = LinkedinScraper(link)
        elif "indeed" in link:
            page_scraper = IndeedScraper(link)
        elif "totaljobs" in link:
            page_scraper = TotalJobsScraper(link)
        elif "reed" in link:
            page_scraper = ReedScraper(link)
        elif "welcome" in link:
            page_scraper = WelcomeToTheJungleScraper(link)
        else:
            logger.error("Please insert a supported job posting website link")
            return redirect(url_for("data.add_auto"))

        company_name = page_scraper.get_company_name()
        is_recruiter = auto_form.is_recruiter_auto.data
        if is_recruiter.lower() == "yes":
            company_name = f"N/A [{company_name}]"

        location = page_scraper.get_location()
        position_name = page_scraper.get_position_name()

        date_calculator = DateCalculator()
        date = date_calculator.get_date()

        new_entry = JobListing(
            company = company_name,
            role = position_name,
            link = link,
            location = location,
            date = date,
            site = page_scraper.site,
            cv_stage = "",
            interview_stage = "",
        )
        db.session.add(new_entry)
        changes = db.session.commit()
        print(changes)
        logger.info("New job application entry added.")
        return redirect(url_for("data.database", sort_by="date"))

    return render_template("add.html", auto_form=auto_form, manual_form=ManualEntry())


@data.route("/tools/add", methods=['POST'])
def add_manual():
    # TODO: not working
    manual_form = ManualEntry()
    if manual_form.validate_on_submit():
        print("manual validated")
        return redirect(url_for("data.database", sort_by="date"))
    return render_template("add.html", auto_form=AutoEntry(), manual_form=manual_form)


@data.route("/tools/delete")
def delete():
    JobListing.query.delete()
    db.session.commit()
    return redirect(url_for("tools"))