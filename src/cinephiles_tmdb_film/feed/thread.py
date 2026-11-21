"""
Project: cinephiles-tmdb-film
File: thread.py
Description: Desktop application to help users better understand their
             film preferences using the Movie Database (TMDB) dataset.

Author(s): Kevin Tyrrell, Shruthi Raghavan
License: GNU General Public License v3.0 (GNU GPLv3)
Created: 2026-11-19
"""

from typing import Optional

from PySide6.QtCore import QObject, QThread, QTimer, Qt, Signal, Slot, SignalInstance

from cinephiles_tmdb_film.api.tmdb_client import TMDBClient
from cinephiles_tmdb_film.feed.feed import MovieFeed
from cinephiles_tmdb_film.models.data_model import Movie


class FeedWorker(QObject):
    _THREAD_POLL_DELAY_MS: int = 100  # prevents CPU cycling when there's no work to be done
    _THREAD_RETRY_MS: int = 3000  # hold-off time, when rare event in which thread get an exception
    _SHUTDOWN_TIMEOUT_MS: int = 30000  # amount of time for a shutdown to be considered graceful

    # Events which the GUI will subscribe to
    batch_ready: SignalInstance = Signal(object)  # tuple[MovieCard, ...]
    favorites_changed: SignalInstance = Signal(object)  # tuple[Movie, ...]
    statistics_changed: SignalInstance = Signal(object)  # tuple[tuple[str, str], ...]
    error: SignalInstance = Signal(str)

    # Events from the GUI which we subscribe to
    request_batch: SignalInstance = Signal()
    toggle_favorite: SignalInstance = Signal(object)  # Movie | int
    _stop_requested: SignalInstance = Signal()

    def __init__(self, client: TMDBClient) -> None:
        super().__init__()
        self.__client: TMDBClient = client
        self.__running: bool = True
        self.__batch_requested: bool = True
        self.__feed: Optional[MovieFeed] = None
        self.__thread: QThread = QThread()
        self.moveToThread(self.__thread)  # redirect event callbacks to this thread instead

        self.__timer: Optional[QTimer] = None  # QTimer is bound to the thread that creates it, so wait to do so

        A = (self.request_batch, self.toggle_favorite, self._stop_requested)
        B = (self._on_request_batch, self._on_toggle_favorite, self._on_stop)
        for signal, slot in zip(A, B): signal.connect(slot, Qt.ConnectionType.QueuedConnection)
        self.__thread.started.connect(self._start)  # start cannot be a queued connection

    def launch(self) -> None:
        """
        Schedules the feed worker to begin start-up on the worker thread
        """
        self.__thread.start()

    def shutdown(self) -> bool:
        """
        Informs the worker thread that it needs to terminate soon

        :return: True if the thread ended gracefully
        """
        if not self.__thread.isRunning(): return True
        self._stop_requested.emit()  # signal the worker thread
        return self.__thread.wait(self._SHUTDOWN_TIMEOUT_MS)  # freezes gui

    def _schedule(self, delay_ms = 0) -> None:  # schedule the next update
        if not self.__running: return
        self.__timer.start(delay_ms)  # by default, set to 'when next available'

    def _tick(self) -> None:  # primary engine of the thread, oversees flow of movies
        if not self.__running: return
        if self.__batch_requested and self.__feed.has_batch:
            self.__batch_requested = False
            self.batch_ready.emit(self.__feed.take_batch())  # hand batch over to GUI
        try:
            self.__feed.step()
        except Exception as e:  # should almost never occur
            self.error.emit(f"movie feed step failed: {e}")  # inform GUI thread that something went wrong
            self._schedule(self._THREAD_RETRY_MS)
        else: self._schedule(self._THREAD_POLL_DELAY_MS if self.__feed.full else 0)  # idle on no work left

    @Slot()
    def _start(self) -> None:  # automatically called on worker thread by thread.start
        self.__feed = MovieFeed(self.__client)
        self.__timer = QTimer(self)
        self.__timer.setSingleShot(True)  # our timers are variable depending on certain factors
        self.__timer.timeout.connect(self._tick)
        self._publish_favorites()
        self._schedule()  # begin scheduling loop

    @Slot()
    def _on_request_batch(self) -> None:
        if not self.__running: return
        if self.__feed.has_batch:
            self.__batch_requested = False
            self.batch_ready.emit(self.__feed.take_batch())  # hand batch over to GUI
        else: self.__batch_requested = True

    @Slot(object)
    def _on_toggle_favorite(self, movie: object) -> None:
        if not self.__running: return
        if not isinstance(movie, (Movie, int)): return  # should never occur
        try:
            self.__feed.favorite(movie)
            self._publish_favorites()  # alert favorites changed
        except Exception as e:  # should never occur
            self.error.emit(f"favorites could not be updated: {e}")

    @Slot()
    def _on_stop(self) -> None:
        self.__running = False
        try:
            self.__timer.stop()
            if self.__feed is not None: self.__feed.close()
        finally:
            QThread.currentThread().quit()

    def _publish_favorites(self) -> None:  # a change in favorites means statistics update
        self.favorites_changed.emit(self.__feed.favorites)
        self.statistics_changed.emit(self.__feed.statistics)
