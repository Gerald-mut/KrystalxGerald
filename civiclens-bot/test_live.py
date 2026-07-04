# test_live.py
from services.deepseek import query_deepseek
from services.document_search import search_documents
from state_machine import handle_message

print("=========================================")
print("  CivicLens AI: Live Integration Tests   ")
print("=========================================\n")

print("1. Testing Direct DeepSeek Connection...")
ans = query_deepseek("You are a helpful assistant.", "Hello! If you hear me, reply with 'System online'.")
print("👉 Response:", ans)
print("-" * 50)

print("\n2. Testing 'Ask Civic AI' with context retrieval...")
resp = search_documents("What is the Housing Levy?")
print("👉 Answer:")
print(resp["answer"])
print("👉 Source Reference:", resp.get("source"), "-", resp.get("clause"))
print("-" * 50)

print("\n3. Testing 'Ask Civic AI' Out-of-Scope Blocking...")
resp_out = search_documents("How do I bake a cake?")
print("👉 Answer:")
print(resp_out["answer"])
print("-" * 50)

print("\n4. Testing Memorandum Generation Flow...")
user = "test_user_live"
handle_message(user, "hello")      # Start session
handle_message(user, "2")          # Select Public Participation
handle_message(user, "Nairobi")    # Select Nairobi County
handle_message(user, "1")          # Select Event 1 (Affordable Housing Bill)
memo_resp = handle_message(
    user, 
    "I am concerned that the housing levy will make it difficult for low-income workers to pay rent."
)
print("👉 Memorandum Response:")
print(memo_resp)
print("=========================================")
