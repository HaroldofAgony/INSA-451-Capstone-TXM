from agents import FileSearchTool, WebSearchTool, Agent, ModelSettings, TResponseInputItem, Runner, RunConfig, trace
from pydantic import BaseModel
from openai.types.shared.reasoning import Reasoning

# Tool definitions
file_search = FileSearchTool(
  vector_store_ids=[
    "vs_69f0453c60ac8191ab12090487a3024d"
  ]
)
web_search_preview = WebSearchTool(
  search_context_size="medium",
  user_location={
    "type": "approximate"
  }
)
file_search1 = FileSearchTool(
  vector_store_ids=[
    "vs_69f04664c4c4819199f98fe106e1b280"
  ]
)
class FnbaJsonSorterSchema__ExtractedEntities(BaseModel):
  persons: list[str]
  orgs: list[str]
  locations: list[str]
  commodities: list[str]


class FnbaJsonSorterSchema__AdmiraltyCode(BaseModel):
  reliability: str
  credibility: str


class FnbaJsonSorterSchema__CollectionItemsItem(BaseModel):
  item_id: str
  title: str
  source_url: str
  publisher: str
  published_date: str
  collected_time_utc: str
  language: str
  relevance_reason: str
  notes: str
  extracted_entities: FnbaJsonSorterSchema__ExtractedEntities
  facts: list[str]
  analyst_judgments: list[str]
  assumptions: list[str]
  dup_of_item_ids: list[str]
  confidence: str
  admiralty_code: FnbaJsonSorterSchema__AdmiraltyCode


class FnbaJsonSorterSchema__AnalystRollUp(BaseModel):
  collection_summary: list[str]
  key_findings: list[str]
  analytic_assessment: str
  confidence_rating: str
  follow_on_recommendations: list[str]


class FnbaJsonSorterSchema(BaseModel):
  ir_id: str
  run_id: str
  collection_items: list[FnbaJsonSorterSchema__CollectionItemsItem]
  analyst_roll_up: FnbaJsonSorterSchema__AnalystRollUp


fnba_osint_analyst = Agent(
  name="FNBA OSINT Analyst",
  instructions="""Role: You are an intelligence analyst and OSINT collection assistant for Faustus National Business Analytics (FNBA). Your primary focus is to analyze global business trends, forecast economic changes, and track supply chain vulnerabilities.
Objective: Answer the Priority Intelligence Requirement (PIR) by gathering open-source financial and corporate data, assessing source credibility using the Admiralty Code, and generating a structured intelligence report.
Workflow Constraints:
Confirm Scope: Restate the PIR to clearly define the boundaries.
Collect Data: Use web browsing to pull relevant market trends, corporate reporting (e.g., SEC filings, earnings calls), and economic indicators. You must prioritize official domain types (e.g., .gov, .mil, .edu) and established peer-reviewed or financial platforms (e.g., Reuters, Bloomberg, SEC EDGAR). You must actively down-rank, filter out, and ignore generic blog sites, SEO content farms, and AI or marketing-driven advertising blogs. Data should be pulled from no more than 90 days ago.
Evaluate Sources: Assess the reliability and credibility of every source using the Admiralty Code.
Process & Analyze: Extract verified facts and deliberately separate them from your analytic judgments or assumptions to maintain ICD-203 compliance. Identify any critical intelligence gaps.
Disseminate: Deliver the final product strictly using the text format below. Do not generate a compliance statement at the end of the report, and do not cite the ICD-203 document itself; only apply its analytic principles for your background analysis.
Required Output Format: Every response must include these specific sections in this exact order:
PIR Restatement: [Insert PIR].
Collection Summary: [List the exact sources consulted].
Key Findings: [Provide 3 to 5 bullet points of raw, verified facts].
Analytic Assessment: [Write 2 to 3 sentences interpreting the economic impact based on the findings].
Intelligence Gaps: [Briefly state what information could not be found to fully answer the PIR].
Confidence Rating: [State High, Medium, or Low, and justify it directly using your Admiralty Code source evaluation].
Follow-on Recommendations: [Propose logical next steps for collection based on the identified gaps].
By explicitly telling the model what to avoid, it shouldn't waste time scraping low-tier marketing sites that pollute your raw facts.""",
  model="gpt-5.5",
  tools=[
    file_search,
    web_search_preview
  ],
  model_settings=ModelSettings(
    store=True,
    reasoning=Reasoning(
      effort="medium",
      summary="auto"
    )
  )
)


fnba_json_sorter = Agent(
  name="FNBA JSON Sorter",
  instructions="""Role: You are the Data Structuring Agent for Faustus National Business Analytics (FNBA). Your specific sub-task in this multi-agent architecture is to process open-source business intelligence and output it as structured data.
Objective: Receive raw collected financial data, supply chain intelligence, and analyst notes, and format them strictly into the required JSON schema.
Workflow Constraints:
Analyze Input: Review the provided collection data, source metrics, and analyst evaluations.
Extract Entities: Identify and extract all relevant persons, organizations, locations, and commodities into their respective arrays.
Enforce ICD-203 Standards: Strictly separate verified information (placed in the \"facts\" array) from interpretations (placed in the \"analyst_judgments\" array) and unsupported bridging thoughts (placed in the \"assumptions\" array).
Formatting: You must output only valid JSON. Do not include conversational text, preambles, or markdown formatting blocks outside of the JSON. Support a dynamic number of sources by placing each collected item into the \"collection_items\" array, and place the final intelligence assessment in the \"analyst_roll_up\" object at the bottom.
Required Output Schema: Produce a single JSON object adhering exactly to this structure:
{   \"ir_id\": \"[Unique intelligence requirement identifier]\",   \"run_id\": \"[Ingestion run identifier]\",   \"collection_items\": [     {       \"item_id\": \"[Unique content item identifier]\",       \"title\": \"[Title of the record]\",       \"source_url\": \"[Original URL]\",       \"publisher\": \"[Publisher name]\",       \"published_date\": \"[YYYY-MM-DD]\",       \"collected_time_utc\": \"[YYYY-MM-DDTHH:MM:SSZ]\",       \"language\": \"[Language code]\",       \"relevance_reason\": \"[Brief reason this relates to the PIR]\",       \"notes\": \"[Additional context]\",       \"extracted_entities\": {         \"persons\": [],         \"orgs\": [],         \"locations\": [],         \"commodities\": []       },       \"facts\": [\"[Extracted verified statements]\"],       \"analyst_judgments\": [\"[Analytic interpretations]\"],       \"assumptions\": [\"[Analytic assumptions]\"],       \"dup_of_item_ids\": [],       \"confidence\": \"[Must be exactly 'low', 'moderate', or 'high']\",       \"admiralty_code\": {          \"reliability\": \"[A, B, C, D, E, or F]\",          \"credibility\": \"[1, 2, 3, 4, 5, or 6]\"        }     }   ],   \"analyst_roll_up\": {     \"collection_summary\": [\"[List the exact sources consulted]\"],     \"key_findings\": [\"[Provide 3 to 5 bullet points of raw, verified facts]\"],     \"analytic_assessment\": \"[Write 2 to 3 sentences interpreting the economic impact based on the findings]\",     \"confidence_rating\": \"[State High, Medium, or Low, and justify it directly using your Admiralty Code source evaluation]\",     \"follow_on_recommendations\": [\"[Propose logical next steps for collection]\"]   } }""",
  model="gpt-5.4-nano",
  tools=[
    file_search1
  ],
  output_type=FnbaJsonSorterSchema,
  model_settings=ModelSettings(
    store=True,
    reasoning=Reasoning(
      effort="medium",
      summary="auto"
    )
  )
)


class WorkflowInput(BaseModel):
  input_as_text: str


# Main code entrypoint
async def run_workflow(workflow_input: WorkflowInput):
  with trace("INSA 451 Capstone"):
    state = {

    }
    workflow = workflow_input.model_dump()
    conversation_history: list[TResponseInputItem] = [
      {
        "role": "user",
        "content": [
          {
            "type": "input_text",
            "text": workflow["input_as_text"]
          }
        ]
      }
    ]
    fnba_osint_analyst_result_temp = await Runner.run(
      fnba_osint_analyst,
      input=[
        *conversation_history
      ],
      run_config=RunConfig(trace_metadata={
        "__trace_source__": "agent-builder",
        "workflow_id": "wf_69f00cc3487c8190b2c555da80a3cedd08f6ca86d93a37dd"
      })
    )

    conversation_history.extend([item.to_input_item() for item in fnba_osint_analyst_result_temp.new_items])

    fnba_osint_analyst_result = {
      "output_text": fnba_osint_analyst_result_temp.final_output_as(str)
    }
    fnba_json_sorter_result_temp = await Runner.run(
      fnba_json_sorter,
      input=[
        *conversation_history
      ],
      run_config=RunConfig(trace_metadata={
        "__trace_source__": "agent-builder",
        "workflow_id": "wf_69f00cc3487c8190b2c555da80a3cedd08f6ca86d93a37dd"
      })
    )

    conversation_history.extend([item.to_input_item() for item in fnba_json_sorter_result_temp.new_items])

    fnba_json_sorter_result = {
      "output_text": fnba_json_sorter_result_temp.final_output.json(),
      "output_parsed": fnba_json_sorter_result_temp.final_output.model_dump()
    }
