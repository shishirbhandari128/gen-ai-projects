import argparse
import json

from state import NewsState
from graph import graph


def _append_event(path: str, event: dict):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=True) + "\n")
        f.flush()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True)
    parser.add_argument("--thread-id", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    init_state: NewsState = {
        "topic": args.topic.strip(),
        "plan": None,
        "research_queries": None,
        "required_sections": None,
        "output_format": None,
        "research_notes": None,
        "extracted_claims": None,
        "draft": None,
        "fact_report": None,
        "revision_count": 0,
        "edited": None,
        "final": None,
        "memory_context": None,
        "execution_log": [],
        "status": None,
        "error": None,
    }
    run_config = {"configurable": {"thread_id": args.thread_id}}

    try:
        final_state = None
        for step_output in graph.stream(init_state, config=run_config):
            for node_name, node_state in step_output.items():
                final_state = node_state
                _append_event(args.out, {"type": "step", "node": node_name, "state": node_state})

        _append_event(args.out, {"type": "done", "final_state": final_state})
    except Exception as e:
        _append_event(args.out, {"type": "error", "message": str(e)})


if __name__ == "__main__":
    main()
