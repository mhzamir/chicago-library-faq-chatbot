from src.chatbot import LibraryFAQChatbot, load_entries

def test_renewal_question_matches_cpl():
    bot = LibraryFAQChatbot(load_entries())
    result = bot.ask("How do I renew my Chicago Public Library books?", top_k=1)[0]
    assert result["library"] == "Chicago Public Library"
    assert result["source_url"].startswith("https://www.chipublib.org/")
