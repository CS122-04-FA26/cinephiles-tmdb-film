# # Cinephiles - CS122 Final Project

## Overview

**Cinephiles** is a Python desktop application that helps users discover movies they'll enjoy. It doesn't ask users to fill out surveys or type in preferences. It shows a set of movie posters, and the user simply picks the one they like most. With each round, the app builds a clearer picture of the user's taste, displays that picture in plain language, and uses it to point the user toward movies they're likely to gravitate toward.

## The Problem

Finding the right movie is harder than it seems. There are hundreds of thousands of films to choose from, and personal taste is complex: it can depend on era, genre, budget, popularity, and whether someone agrees with critics or with the general audience. Most people can't easily describe their own taste, but they can usually tell which of two movies they'd rather watch.

Cinephiles turns that simple instinct into a taste profile. It uses TMDB's data to expand on the user's choices and suggest more films that fit.

## Goals

The application aims to:

- **Collect preferences naturally.** Gather a snapshot of the user's film taste through simple poster selections.
- **Build and display a taste model.** Show the user a readable summary of what they seem to enjoy.
- **Give clear direction.** Suggest content the user is likely to enjoy.
- **(Stretch) Support multiple users.** Help a group of people find overlap in what they should watch together.

## Who It's For

Movies are one of the most accessible hobbies there is, with almost no barrier to entry, so the potential audience is effectively universal. Recommendation algorithms are also a major and profitable industry, which shows real demand for tools that help people find content they'll enjoy.

## How the App Works

1. The app displays a grid of **8 movie posters**.
2. The user selects the movie they like most or most want to see.
3. A new set of posters appears. The user can repeat this as many times as they like.
4. Below the posters, a **"Your Taste"** panel updates after each pick with statements such as:
   - *"You tend to like movies made in the 80s."*
   - *"You prefer blockbusters over smaller films."*
   - *"Your tastes tend to disagree with film critics."*
   - *"Your tastes tend to agree with movie viewers."*
   - *"Your favorite genres are horror & action."*

These insights are calculated from the TMDB attributes of the movies the user picks, such as release date, genres, popularity, budget, and ratings.

## Dataset: TMDB

| Field             | Details |
|-------------------|---------|
| **Name**          | The Movie Database (TMDB) |
| **Source**        | [developer.themoviedb.org](https://developer.themoviedb.org/docs/getting-started) |
| **Access method** | REST API (requires a free API key) |
| **Size**          | Variable, depending on the endpoints and requests used. TMDB catalogs roughly 1,000,000 movies. |
| **Contents**      | Movies, TV shows, episodes, actors, crew, posters, ratings, genres, and more |

**Scope for this project:** We will primarily use movie endpoints. If time and scope permit, we may expand to actor and director data.

**Why TMDB?** A dataset covering the vast majority of films ever made can be used in many different ways, which gives us flexibility in designing the application. Film is also a mainstream, accessible hobby. Together, these make TMDB a strong foundation for a creative and engaging application.

## Architecture

### Design Decisions

- **Desktop application.** Cinephiles runs as a desktop app with a GUI built in PySide6, keeping the team's focus on the data and logic.
- **Test-driven development.** Every component has matching tests, so the team always knows what is working.
- **Local caching with SQLite.** Every API response is saved to a local SQLite database, so the same information is never requested twice. This makes the app faster and keeps it within TMDB's rate limits.
- **Data handling with pandas.** API responses are converted into pandas DataFrames, which makes the data easier to clean, filter, and analyze.

### Data Flow

1. **Fetch.** Movie data is requested from the TMDB API.
2. **Cache.** Responses are saved to SQLite, and the cache is checked before any new request.
3. **Process.** Data is loaded into pandas DataFrames for cleaning and filtering.
4. **Select.** The user picks their favorite from a set of posters.
5. **Model.** Each choice updates the user's taste profile.
6. **Recommend.** The app shows a taste summary and suggests matching movies.
7. **Repeat.** The next round of posters is based on the updated profile.

## Tech Stack

| Component       | Tool               | Purpose                                      |
|-----------------|--------------------|----------------------------------------------|
| Language        | Python 3.11+       | Core language                                |
| GUI             | PySide6            | Desktop interface (poster grid, taste panel) |
| Data source     | TMDB API           | Movie data and poster images                 |
| HTTP requests   | `requests`         | Calling the TMDB API                         |
| Data processing | pandas             | Cleaning and analyzing API responses         |
| Caching         | SQLite (`sqlite3`) | Storing API responses locally                |
| Testing         | pytest             | Test-driven development                      |
| Exploration     | Jupyter Notebook   | Data exploration and visualization           |

## Repository Structure

```
cinephiles-tmdb-film/
├── README.md          # Project overview 
├── data/              # Data download/setup instructions
├── notebooks/         # Exploratory analysis and visualization notebooks
├── src/               # Application source code
├── tests/             # Test files
├── requirements.txt   # Python dependencies
└── .gitignore         # Standard ignores
```

## Getting Started

### Prerequisites

- Python 3.11+
- A free TMDB account and API key: [developer.themoviedb.org](https://developer.themoviedb.org/docs/getting-started)

### Installation

```bash
git clone https://github.com/CS122-04-FA26/cinephiles-tmdb-film.git
cd cinephiles-tmdb-film
pip install -r requirements.txt
```



## Team Information:

 - Team: #5
 - Name: Cinephiles
 - Member: Kevin Tyrrell
 - Member: Shruthi Raghavan
