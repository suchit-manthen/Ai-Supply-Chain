"""Assemble the complete report content model."""
from content_back import back_chapters, refs_and_appendix
from content_front import front_matter
from content_lit import literature_and_problem
from content_mid import mid_chapters

BLOCKS = front_matter() + literature_and_problem() + mid_chapters() + back_chapters() + refs_and_appendix()

FIRST_CHAPTER = next(i for i, block in enumerate(BLOCKS) if block["t"] == "chapter")
PRELIM_BLOCKS = BLOCKS[:FIRST_CHAPTER]
CHAPTER_BLOCKS = BLOCKS[FIRST_CHAPTER:]
