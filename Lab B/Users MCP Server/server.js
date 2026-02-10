import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import axios from "axios";

const server = new McpServer({
  name: "Users Service",
  version: "1.0.0",
});

const USERS_API = "https://jsonplaceholder.typicode.com/users";

server.tool(
  "getUser",
  { id: z.number() },
  async ({ id }) => {
    try {
      const response = await axios.get(`${USERS_API}/${id}`);
      const data = response.data;
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(data, null, 2),
          },
        ],
      };
    } catch (err) {
      const message = err.response?.status === 404
        ? `User with id ${id} not found`
        : err.message || "Failed to fetch user";
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify({ error: message }),
          }
        ]
      };
    }
  }
);

const transport = new StdioServerTransport();
await server.connect(transport);