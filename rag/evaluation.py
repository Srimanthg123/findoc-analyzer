import time
from ragas import evaluate
from ragas.metrics import answer_relevancy, faithfulness
from datasets import Dataset

# Import your routing engine to test it
from .retriever import financial_query_engine

def run_evaluation():
    print("📊 Starting System Evaluation against SLOs...")
    
    # 1. Sample test cases for evaluation
    test_questions = [
        "What was the total revenue for TechVision in 2024?",
        "What are the main cybersecurity risks mentioned in the report?"
    ]
    
    # Expected answers (Ground Truth)
    ground_truths = [
        ["Total revenue for TechVision in 2024 was $1.83 billion."],
        ["Cybersecurity risks include data breaches, security incidents leading to financial loss, and regulatory penalties."]
    ]
    
    answers = []
    contexts = []
    
    # 2. Measure Latency and Collect Answers
    start_time = time.time()
    for q in test_questions:
        response = financial_query_engine.query(q)
        answers.append(str(response))
        # Extract source nodes (context) used by LlamaIndex to generate the answer
        contexts.append([node.get_text() for node in response.source_nodes])
        
    avg_latency = (time.time() - start_time) / len(test_questions)
    print(f"⏱️ Average Query Latency: {avg_latency:.2f} seconds (SLO < 5.0s)")

    # 3. Format data for Ragas Evaluation
    data = {
        "question": test_questions,
        "answer": answers,
        "contexts": contexts,
        "ground_truths": ground_truths
    }
    dataset = Dataset.from_dict(data)

    print("🧠 Running Ragas Metrics (Faithfulness & Relevancy)...")
    print("⏳ (This might take a moment as it uses the LLM to evaluate itself...)")
    
    # 4. Evaluate using the standard Ragas metrics
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy],
    )
    
    print("\n✅ Evaluation Results:")
    print(result)

if __name__ == "__main__":
    run_evaluation()