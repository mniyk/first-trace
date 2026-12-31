from inspect import cleandoc
from typing import TypedDict

from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph

from first_trace.config import OLLAMA_BASE_URL, OLLAMA_MODEL


class State(TypedDict):
    alert: str
    results: list[str]
    next_check: str


def plan(state: State):
    model = ChatOllama(
        base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL, reasoning=False, temperature=0
    )
    prompt = cleandoc(f"""あなたは障害を調査する担当者です。
    次に調べる場所を、Prometheus、OpenSearch、Jaegerから1つ選び、名前だけを答えてください。

    - Prometheus: エラー率やCPUなどの数値
    - OpenSearch: ログ
    - Jaeger: 処理の流れ

    アラート: {state["alert"]}
    これまでの結果: {state["results"]}""")
    response = model.invoke(prompt)
    return {"next_check": response.content}


graph = (
    StateGraph(State)
    .add_node(plan)
    .add_edge(START, "plan")
    .add_edge("plan", END)
    .compile()
)

if __name__ == "__main__":
    print(
        graph.invoke(
            {
                "alert": "広告サービスのエラー率が上昇",
                "results": ["Prometheus: GetAdsだけが失敗している"],
                "next_check": "",
            }
        )
    )
