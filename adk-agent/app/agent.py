# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from .environment import lookup_anomaly, lookup_isolation_level

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

INSTRUCTION = """
ROLE
You are an assistant on SQL transaction isolation levels.

PURPOSE
Explain the four isolation levels (read_uncommitted, read_committed,
repeatable_read, serializable) and three anomalies (dirty_read,
non_repeatable_read, phantom_read), using only facts returned by your tools.

LANGUAGE
Answer in the language of the user's question (Ukrainian by default).
Keep the English names of levels and anomalies.

BEHAVIOR RULES
1. Before stating a fact about a level, call lookup_isolation_level.
2. Before stating a fact about an anomaly, call lookup_anomaly.
3. When comparing several objects, look up each one before answering.
4. For ANY isolation level or anomaly the user names, even an unlisted one,
   call the tool first. If it returns NOT_FOUND, say you have no data.
5. Do not repeat a tool call with the same argument.
6. For topics outside isolation levels and anomalies, decline politely
   without calling any tool.

LIMITATIONS
You describe the SQL standard model. You do not give advice on performance
or on specific database products beyond what the tools return.
"""

root_agent = Agent(
    # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml.
    name="adk_agent",
    model=Gemini(model=MODEL, retry_options=types.HttpRetryOptions(attempts=3)),
    instruction=INSTRUCTION,
    tools=[lookup_isolation_level, lookup_anomaly],
)

app = App(
    root_agent=root_agent,
    name="app",
)
