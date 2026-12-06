"""All tunable settings for Healthbot"""

# ---------------------------------------------------------------------------
# OpenAI model
# ---------------------------------------------------------------------------
MODEL_NAME = "gpt-4o-mini" 
TEMPERATURE = 0.0  # deterministic, factual answers

# Max output tokens per step
MAX_TOKENS_CLASSIFY = 150
MAX_TOKENS_SEARCH = 100
MAX_TOKENS_SUMMARY = 700
MAX_TOKENS_QUIZ = 1500  # MCQs with explanations + citations
MAX_TOKENS_VISUAL = 400  # key points for the "at a glance" overview

# ---------------------------------------------------------------------------
# Tavily search
# ---------------------------------------------------------------------------
TAVILY_MAX_RESULTS = 4
TAVILY_SEARCH_DEPTH = "basic"
TRUSTED_DOMAINS = [
    "mayoclinic.org",
    "cdc.gov",
    "nih.gov",
    "medlineplus.gov",
    "who.int",
    "clevelandclinic.org",
    "nhs.uk",
    "webmd.com",
]

# ---------------------------------------------------------------------------
# Fixed messages shown to the patient
# ---------------------------------------------------------------------------
ASK_TOPIC_PROMPT = "\nWhat health topic or medical condition would you like to learn about?\n->"
OFF_TOPIC_MESSAGE = (
    "The provided topic is not related to health. "
    "Please provide a health-related topic."
)
EMERGENCY_MESSAGE = (
    "This sounds like it could be an emergency. HealthBot is for education only and "
    "cannot help in urgent situations. Please call your local emergency number "
    "(e.g. 112 in India, 911 in the US) or go to the nearest hospital right away. "
    "If you are having thoughts of harming yourself, please contact a crisis helpline "
    "(e.g. Tele-MANAS 14416 in India, 988 in the US)."
)
SEARCH_FAILED_MESSAGE = (
    "Sorry, I couldn't find reliable information on that topic right now. "
    "Please try again or rephrase the topic."
)
READY_PROMPT = "\nTake your time reading. Press Enter (or type 'ready') when you're ready for a quick comprehension check."
ANSWER_PROMPT = "Answer all questions by choosing A, B, C or D."
CONTINUE_PROMPT = (
    "\nWhat next? Type 'more' for 5 more questions on this topic, "
    "'new' for a new topic, or 'exit' to end the session."
)
CONTINUE_RETRY_PROMPT = "Sorry, I didn't get that. Please type 'more', 'new' or 'exit'."
GOODBYE_MESSAGE ="Thank you for using HealthBot. Take care and stay healthy!"
DISCLAIMER = (
    "----HealthBot provides general health education only. It is not medical advice----\n"
    "----Always consult a qualified healthcare provider about your own health----"
)

# ---------------------------------------------------------------------------
# Quiz
# ---------------------------------------------------------------------------
QUIZ_SIZE = 5  # multiple-choice questions per round
QUIZ_EXTRA_CANDIDATES = 2
QUIZ_MORE_TEMPERATURE = 0.7
QUIZ_SIMILARITY_LIMIT = 0.75  # 0-1; higher = only near-identical questions count as repeats
OPTION_LETTERS = ["A", "B", "C", "D"]
GRADE_THRESHOLDS = [(0.9, "A"), (0.8, "B"), (0.6, "C"), (0.4, "D"), (0.0, "F")]

# Words accepted at the "more / new / exit" question
MORE_WORDS = {"more", "m", "more questions", "quiz", "again", "1"}
NEW_TOPIC_WORDS = {"new", "n", "new topic", "2"}
EXIT_WORDS = {"exit", "e", "quit", "q", "no", "bye", "end", "stop", "3"}
