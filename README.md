# cinephiles-tmdb-film

Desktop application to help users better understand their film preferences using the Movie Database (TMDB) dataset.

---

### Overview

To identify the user's film preferences, `cinephiles-tmdb-film` presents movie posters and invites users to select their favorites. Each selection refines a local taste profile: a collection of statistics that translates the user's film choices into clear, plain-language observations about their preferences. Individual statistics only report a conclusion once sufficient evidence has accumulated to support a reasonably confident assessment.

---

## [-] Content

- **Application Startup** - Quick setup and runtime
- **Usage** - Instructions on how to interact with the app
- **Screenshots** - Demonstration of the GUI frame
- **Project Structure** - Program modules & directories
- **Design Notes** - Brief explanations of internal design
- **Data & Privacy:** - List saved & network data used by the app
- **Team Information** - Authorship; misc class information
- **Attribution & License** - TMDB API Attribution & GNU GPL3 licensing

## [-] Application Startup

### Prerequisites

- Python 3.12+
- pip

### Installation

> [!WARNING]
> **An API key is required to run the application.**
> You will be prompted to paste-in a TMDB API key upon first launch.
> Obtain one from [The Movie Database (TMDB)](https://developer.themoviedb.org/docs/getting-started).

##### Windows
```bash
git clone https://github.com/CS122-04-FA26/cinephiles-tmdb-film.git
cd cinephiles-tmdb-film
python -m venv .venv
.venv\Scripts\activate
python -m pip install .
cinephiles-tmdb-film
```
##### Linux/macOS
```bash
git clone https://github.com/CS122-04-FA26/cinephiles-tmdb-film.git
cd cinephiles-tmdb-film
python -m venv .venv
source .venv/bin/activate
python -m pip install .
cinephiles-tmdb-film
```

### Uninstallation

##### Windows
```bat
rmdir /s /q "%LOCALAPPDATA%\cinephiles-tmdb-film" 2>nul
```
##### Linux
```bash
rm -rf "${XDG_CACHE_HOME:-${HOME}/.cache}/cinephiles-tmdb-film"
rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/cinephiles-tmdb-film"
```
##### macOS
```bash
rm -rf "${HOME}/Library/Caches/cinephiles-tmdb-film"
rm -rf "$HOME/Library/Application Support/cinephiles-tmdb-film"
```

## [-] Usage

> **First-Time Setup:** On initial launch, the application prompts for a *TMDB API key* and saves it securely in the system keyring.

> **Cold Start:** Starting the program with an empty or sparsely populated cache will result in temporary slow-downs on load. The cache will build itself to an acceptable level before controls are unlocked.

* **Warming Cache:** Each movie displayed is permanently cached, skipping future redundant API queries and cutting load times. Though within a single run, films will not reappear in the *Film Select Panel* after already-being displayed recently.

* **Film Selection:** The panel will display a set of movies (the quantity of which can be configured in [constants.py](src/cinephiles_tmdb_film/utils/constants.py) -> `MOVIE_BATCH_SIZE`). If a favorite film exists among the set, the user can affirm so by clicking it. Alternatively, a new set of films can be displayed by pressing the **Skip / Load New Films** button. In both cases, a new movie set will be displayed.

* **Taste Profile:** Each poster selection will update your local taste stats, surfacing plain-language observations only once confidence is high enough (Statistic implementation details can be found in the [`statistic` module](src/cinephiles_tmdb_film/models/statistics)).

* **Favorites View:** To view your selected movies, remove them as favorites (undoing those statistic changes), the user can open the *Favorites Films Panel* by clicking the `Favorite Films Selected` button in the top-right corner of the app. On the dialog window, *>> Double Click <<* movies to remove them.

## [-] Screenshots

![Main Window Screenshot](res/cinephiles-tmdb-film-screenshot-01.png)
![Favorite View Screenshot](res/cinephiles-tmdb-film-screenshot-02.png)

## [-] Project Structure

```text
cinephiles-tmdb-film/
├── src/
│   └── cinephiles_tmdb_film/
│       ├── api/         # TMDB API client and request handling
│       ├── feed/        # Background worker thread & movie recommendation logic
│       ├── models/      # Core data models (Movie / Statistics)
│       ├── ui/          # PySide6 frames, widgets, dialogs, and QSS stylesheets
│       ├── utils/       # Shared formatting, date, and helper utilities
│       └── main.py      # Application entry point
├── pyproject.toml       # Project metadata, dependencies, and entry point scripts
└── README.md
```

## [-] Design Notes

The GUI never waits on the network. A background worker thread keeps a queue of film cards ready (movie details plus poster image), and the interface hands them to the user in batches of eight. The worker and the GUI communicate only through Qt signals, so every TMDB request, database read, and statistics update stays off the GUI thread.

Films come from a discovery pool that samples TMDB's discover endpoint across random combinations of genre, era, and sort order. It skips the user's favorites and recently shown films, so the choices stay varied and don't just reflect what the user already picked. This helps avoid the 'echo chamber' effect, where existing favorites would curb user decision-making.

Every TMDB response is stored in a local SQLite cache, so the same request is never made twice. Each favorite feeds a set of statistics that weight evidence by cast billing order, bucket films by era and runtime, and discount categories the user sees more often. A statistic stays silent until enough evidence supports a conclusion.

## [-] Data & Privacy

* **Local Storage:** A list of user-favorite movie IDs is permanently stored and frequently saved to during runtime. Location dependent on operating system (see: [Uninstallation](#Uninstallation)). Implementation detail can be found in [favorites.py](src/cinephiles_tmdb_film/database/favorites.py).
* **Local Cache:** An SQLite database, created through the [pysqlite3 library](https://pypi.org/project/pysqlite3/) and accessed/mutated through the [PyPika library](https://pypika.readthedocs.io/en/latest/), is used to prevent redundant API requests. Location dependent on operating system (see: [Uninstallation](#Uninstallation)). Implementation detail can be found in [request_cache.py](src/cinephiles_tmdb_film/database/request_cache.py).

> Note: This cache can get relatively large (100MB+) from normal use.

| Field     | Description                                                                                                                                                 |
|-----------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `HASH`    | SHA-256 hash of the original request, used as the primary key to uniquely identify cached requests. Request parameters are sorted so hash stays consistent. |
| `REQUEST` | Original TMDB request string, stored as sent to the API.                                                                                                    |
| `PAYLOAD` | JSON response payload returned by TMDB, stored for reuse without repeating the network request.                                                             |

* **API Requests:** Program automatically sends API queries through the `requests` module. TMDB API key is saved internally through the [`keyring` library](https://pypi.org/project/keyring/), which delegates saving/retrival to the OS credential store. Implementation detail can be found in the [`api/` module](src/cinephiles_tmdb_film/api).

| Endpoint                                                                                                       | Frequency                    | Cachable | API Key Use | Description                                    |
|----------------------------------------------------------------------------------------------------------------|------------------------------|----------|-------------|------------------------------------------------|
| [https://api.themoviedb.org/3/movie/{movie_id}](https://developer.themoviedb.org/reference/movie-details)      | Up to 35 times a second*     | Yes      | Yes         | Retrieves information about a particular film  |
| [https://api.themoviedb.org/3/discover/movie](https://developer.themoviedb.org/reference/discover-movie)       | Less than 5 times per second | No       | Yes         | Yields up to 20 movie IDs, based on parameters |
| [https://image.tmdb.org/t/p/w{poster_width}/{poster_hash}](https://developer.themoviedb.org/docs/image-basics) | Up to 35 times a second      | No       | No          | Movie poster retrieval from TMDB CDN           |

## [-] Team Information:
 - Team: #5
 - Name: Cinephiles
 - Member: Kevin Tyrrell
 - Member: Shruthi Raghavan
 - Course ID: FA26: CS-122 Sec 04
 - Course Name: Advanced Python

## [-] Attribution & License

* [TMDB Attribution Requirements](https://www.themoviedb.org/about/logos-attribution)
* [TMDB Attribution Logos](https://www.themoviedb.org/about/logos-attribution)

<img src="https://www.themoviedb.org/assets/v4/logos/v2/blue_long_2-9665a76b1ae401a510ec1e0ca40ddcb3b0cfe45f1d51b77a308fea0845885648.svg" alt="TMDB Attribution" width="225">

This is a non-commercial educational project developed for
academic purposes.

This product uses the TMDB API but is not endorsed or certified
by TMDB.

Movie metadata and images are provided by
[The Movie Database (TMDB)](https://www.themoviedb.org).


### License

Documentation is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Code is licensed under the [GNU General Public License v3.0](LICENSE)
