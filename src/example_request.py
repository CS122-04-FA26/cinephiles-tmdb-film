
"""
Example script used as a proof of concept

API_KEY is a stand-in for your TMDB api key.
Never save your API key in this file. Actual
project runtime will have it stored safely
outside of the repository files.

To retrieve your API key, visit:
https://developer.themoviedb.org/docs/getting-started
"""

import requests

from requests import Response

def main(args=None):
    API_KEY: str = pass  # API key redacted, request API key, explained above
    URL: str = "https://api.themoviedb.org/3/movie/popular" # endpoint

    req_payload: dict[str, str] = { "api_key": API_KEY }
    response: Response = requests.get(URL, params = req_payload)
    res_payload: str = response.json()  # output shown below

    for movie in res_payload.get("results", []):
        print(movie["title"])
     
"""
cinephiles-tmdb-film  git(master) python src/example_request.python

Spider-Man: Brand New Day
Coyote vs. Acme
Colony
The Odyssey
The End of Oak Street
The Mongoose
Mutiny
Moana
Drawn Together
Shape of My Heart
Loves of a French Pussycat
Resident Evil
Cavegirl
Mayday
The Runner
Ghost in the Cell
Zip Wire
Vishwanath & Sons
Toy Story 5
Clash of the Thundermans
"""


if __name__ == "__main__":
    main()

