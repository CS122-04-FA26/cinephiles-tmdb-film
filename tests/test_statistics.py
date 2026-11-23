
import unittest

from pathlib import Path

from cinephiles_tmdb_film.api.tmdb_gateway import TMDBGateway
from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.models.statistics.statistic import BaseStatistic
from cinephiles_tmdb_film.models.statistics.entities.cast_stat import ActorStatistic, ActressStatistic
from cinephiles_tmdb_film.models.statistics.entities.director_stat import DirectorStatistic
from cinephiles_tmdb_film.models.statistics.metrics.genre_stat import GenreStatistic
from cinephiles_tmdb_film.models.statistics.metrics.rating_stat import RatingStatistic
from cinephiles_tmdb_film.models.statistics.metrics.runtime_stat import RuntimeStatistic
from cinephiles_tmdb_film.models.statistics.metrics.era_stat import EraStatistic
from cinephiles_tmdb_film.utils.constants import Project
from cinephiles_tmdb_film.models.data_model import Movie


class TestStatistics(unittest.TestCase):
    def setUp(self) -> None:
        self.db_path: Path = Project.cache_root() / "TestStatistics.db"
        self.client: TMDBClient = TMDBClient()
        self.gateway: TMDBGateway = TMDBGateway(self.client, self.db_path)

    def tearDown(self) -> None:
        self.client.close()
        self.gateway.close()
        self.db_path.unlink(missing_ok = True)

    def _movies(self, ids: list[int]) -> list[Movie]:
        return [Movie.from_dict(self.gateway.get_movie_details(i)) for i in ids]

    def _assert_message(self, stat: BaseStatistic, ids: list[int], expected: str) -> None:
        for movie in self._movies(ids): stat += movie
        message = stat.get_message()
        self.assertIsNotNone(message)
        self.assertIn(expected, message)

    def test_runtime_statistics(self) -> None:
        # Godfather, Godfather 2, Once Upon a Time in America, Ben-Hur
        # Scream, Scream 2, Scream 3, Scream 4, Scream 5, Scream 6
        movies: list[Movie] = self._movies([ 238, 240, 311, 665, 4232, 4233, 4234, 41446, 646385, 934433 ])
        stat: RuntimeStatistic = RuntimeStatistic()
        self.assertIsNone(stat.get_message())
        for movie in movies[:-1]:
            stat.accept(movie)
            self.assertIsNone(stat.get_message())
        stat.accept(movies[-1])
        self.assertIn("Epic", stat.get_message())

    def test_era_statistics(self) -> None:
        # 12 Angry Men, Singin' in the Rain, North by Northwest, Gladiator,
        # The Dark Knight, Slumdog Millionaire, No Country for Old Men, 300
        self._assert_message(EraStatistic(), [
            389, 872, 213, 98, 155, 12405, 6977, 1271 ], "Golden")

    def test_rating_statistics1(self) -> None:
        # Shawshank Redemption, Casablanca, Citizen Kane, Gone with the Wind, Psycho, Amadeus
        self._assert_message(RatingStatistic(), [
            278, 289, 15, 770, 539, 279 ], "Masterpiece")

    def test_rating_statistics2(self) -> None:
        # Scream, Scream 2, Scream 3, Scream 4, Scream 5, Scream 6
        self._assert_message(RatingStatistic(), [
            4232, 4233, 4234, 41446, 646385, 934433 ], "Cult-Classic")

    def test_genre_statistics(self) -> None:
        # Who Framed Roger Rabbit, Se7en, Gone Girl, Total Recall, Knives Out, The Ring
        self._assert_message(GenreStatistic(), [
            856, 807, 210577, 861, 546554, 565 ], "Mystery")

    def test_cast_statistics_1(self) -> None:
        # Titanic, Killers of the Flower Moon, Django Unchained, Shutter Island
        # The Departed, Catch Me If You Can, Inception, Don't Look Up
        # Passengers, Silver Linings Playbook, The Hunger Games, Primetime
        movies: list[Movie] = self._movies([ 597, 466420, 68718, 11324, 1422, 640, 27205,
                                             646380, 274870, 82693, 70160, 1375441 ])
        actor_stat, actress_stat = ActorStatistic(), ActressStatistic()
        for movie in movies:
            for stat in (actor_stat, actress_stat):
                stat.accept(movie)
        self.assertIn("Leonardo DiCaprio", actor_stat.get_message())
        self.assertIn("Jennifer Lawrence", actress_stat.get_message())

    def test_cast_statistics_2(self) -> None:
        # Ocean's Eleven, Ocean's Twelve, Ocean's Thirteen, The Bourne Identity
        # The Bourne Supremacy, The Bourne Ultimatum, The Martian, Good Will Hunting
        # The Departed, Saving Private Ryan, Interstellar, Thor: Ragnarok
        self._assert_message(ActorStatistic(), [
            161, 163, 298, 2501, 2502, 2503, 286217,
            489, 1422, 857, 157336, 284053 ], "Matt Damon")

    def test_director_statistics_1(self) -> None:
        # Batman Begins, The Dark Knight, The Dark Knight Rises, The Thin Red Line
        # 12 Years a Slave, Reservoir Dogs, The Italian Job, The Grand Budapest Hotel
        self._assert_message(DirectorStatistic(), [
            272, 155, 49026, 8741, 76203, 500, 9654, 120467
        ], "Christopher Nolan")

    def test_kevin_statistics1(self) -> None:  # Kevin's favorite movies using the program for a bit
        movies: list[Movie] = self._movies([769, 388, 1542, 272, 1368337, 149, 278, 49047, 280, 137113, 539,
                                            10530, 13475, 676, 165, 11688, 680, 1585, 10674, 1242419, 562,
                                            76341, 11322, 11324, 7485, 1726, 140607, 63, 19908, 581, 710,
                                            196, 329, 14537, 9806, 6479, 85, 857, 218, 603, 98, 9444, 438631,
                                            872, 2024, 621, 9326, 111, 68718, 11252, 1781, 120, 122])
        print()
