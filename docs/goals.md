# Goals

<TODO>


## Statistics

Program should update statistics as each movie selection is made. Each `Statistic` object should accept a `Movie` and process it internally, making API requests to learn more about it, etc. It should also provide a message which translates its state to the user.
```py
class BaseStatistic(ABC):
	def __init__(self, confidence_threshold: float = 0.30) -> None: 
	    self.threshold = confidence_threshold

    def __iadd__(self, movie: Movie) -> BaseStatistic:  # updates the stat

    @abstractmethod
    def get_message(self) -> Optional[str]: pass  # `None` ==> not enough data
```
For implementation, each class holds a private `confidence_threshold` variable which is tailored to it. It controls how "sure" the statistic must be before it is ready to display.

### Statistic Ideas:
* Runtime (You prefer brisk films)
* Era (You prefer 2020s cinema)
* Mainstream (You prefer popular films)
* International (You prefer European-made films)
* Actor (Your favorite actor is likely Cillian Murphy)
* Director (Your favorite director is likely Christopher Nolan)
* Franchise (You tend to enjoy long-running movie series)
* Genre (You tend to prefer Horror films)

## Movies

Each movie selected by the user will be saved in a `.json` file, which is loaded on start / saved on closing. This file only contains the user's list of films (`movie_id`). Upon starting up, the program re-calculates all of these movies and picks up from the point it left off.
