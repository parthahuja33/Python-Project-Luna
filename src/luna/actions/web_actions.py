"""Web-related actions for Luna."""

import webbrowser
from urllib.parse import quote_plus

import pywhatkit
import structlog
import wikipedia

from luna.actions.registry import register_action
from luna.lam_client.schema import ToolParameter, ToolParameterType
from luna.service.permissions import Permission, RiskLevel

logger = structlog.get_logger(__name__)


@register_action(
    name="web_search",
    description="Search the web using Google",
    parameters=[
        ToolParameter(
            name="query",
            type=ToolParameterType.STRING,
            description="Search query",
            required=True,
        )
    ],
    permission=Permission.NETWORK_REQUEST,
    risk_level=RiskLevel.SAFE,
)
def web_search(query: str) -> str:
    """
    Perform a web search.

    Args:
        query: Search query

    Returns:
        Success message
    """
    logger.info("web_search", query=query)
    url = f"https://www.google.com/search?q={quote_plus(query)}"
    webbrowser.open(url)
    return f"Opened Google search for: {query}"


@register_action(
    name="search_images",
    description="Search for images on Google",
    parameters=[
        ToolParameter(
            name="query",
            type=ToolParameterType.STRING,
            description="Image search query",
            required=True,
        )
    ],
    permission=Permission.NETWORK_REQUEST,
    risk_level=RiskLevel.SAFE,
)
def search_images(query: str) -> str:
    """
    Search for images.

    Args:
        query: Search query

    Returns:
        Success message
    """
    logger.info("search_images", query=query)
    url = f"https://www.google.com/search?tbm=isch&q={quote_plus(query)}"
    webbrowser.open(url)
    return f"Opened Google image search for: {query}"


@register_action(
    name="search_youtube",
    description="Search for videos on YouTube",
    parameters=[
        ToolParameter(
            name="query",
            type=ToolParameterType.STRING,
            description="Video search query",
            required=True,
        )
    ],
    permission=Permission.NETWORK_REQUEST,
    risk_level=RiskLevel.SAFE,
)
def search_youtube(query: str) -> str:
    """
    Search YouTube.

    Args:
        query: Search query

    Returns:
        Success message
    """
    logger.info("search_youtube", query=query)
    url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
    webbrowser.open(url)
    return f"Opened YouTube search for: {query}"


@register_action(
    name="play_youtube",
    description="Play a song or video on YouTube",
    parameters=[
        ToolParameter(
            name="query",
            type=ToolParameterType.STRING,
            description="Song or video name",
            required=True,
        )
    ],
    permission=Permission.NETWORK_REQUEST,
    risk_level=RiskLevel.SAFE,
)
def play_youtube(query: str) -> str:
    """
    Play a video on YouTube.

    Args:
        query: Video or song name

    Returns:
        Success message
    """
    logger.info("play_youtube", query=query)
    try:
        pywhatkit.playonyt(query)
        return f"Playing '{query}' on YouTube"
    except Exception as e:
        logger.error("play_youtube_failed", error=str(e))
        raise


@register_action(
    name="wikipedia_summary",
    description="Get a summary from Wikipedia",
    parameters=[
        ToolParameter(
            name="topic",
            type=ToolParameterType.STRING,
            description="Topic to look up",
            required=True,
        ),
        ToolParameter(
            name="sentences",
            type=ToolParameterType.INTEGER,
            description="Number of sentences in summary",
            required=False,
            default=3,
        ),
    ],
    permission=Permission.NETWORK_REQUEST,
    risk_level=RiskLevel.SAFE,
)
def wikipedia_summary(topic: str, sentences: int = 3) -> str:
    """
    Get Wikipedia summary.

    Args:
        topic: Topic to look up
        sentences: Number of sentences

    Returns:
        Wikipedia summary
    """
    logger.info("wikipedia_summary", topic=topic, sentences=sentences)
    try:
        summary = wikipedia.summary(topic, sentences=sentences)
        return summary
    except wikipedia.exceptions.DisambiguationError as e:
        return f"Multiple results found for '{topic}'. Please be more specific. Options: {', '.join(e.options[:5])}"
    except wikipedia.exceptions.PageError:
        return f"No Wikipedia page found for '{topic}'"
    except Exception as e:
        logger.error("wikipedia_summary_failed", error=str(e))
        raise


@register_action(
    name="open_url",
    description="Open a URL in the default browser",
    parameters=[
        ToolParameter(
            name="url",
            type=ToolParameterType.STRING,
            description="URL to open",
            required=True,
        )
    ],
    permission=Permission.BROWSER_CONTROL,
    risk_level=RiskLevel.LOW,
)
def open_url(url: str) -> str:
    """
    Open URL in browser.

    Args:
        url: URL to open

    Returns:
        Success message
    """
    logger.info("open_url", url=url)
    webbrowser.open(url)
    return f"Opened URL: {url}"

