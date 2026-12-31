from inspect import cleandoc
from operator import add
from typing import Annotated, Literal, TypedDict

from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from first_trace.config import OLLAMA_BASE_URL, OLLAMA_MODEL


class State(TypedDict):
    alert: str
    results: Annotated[list[str], add]
    next_check: str


class Plan(BaseModel):
    next_check: Literal["Prometheus", "OpenSearch", "Jaeger"]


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
    response = Plan.model_validate(model.with_structured_output(Plan).invoke(prompt))
    return {"next_check": response.next_check}


def check(state: State):
    return {"results": [f"{state['next_check']}: GetAdsでエラーが出ている"]}


graph = (
    StateGraph(State)
    .add_node(plan)
    .add_node(check)
    .add_edge(START, "plan")
    .add_edge("plan", "check")
    .add_edge("check", END)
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
