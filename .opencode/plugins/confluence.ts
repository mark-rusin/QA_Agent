import { readFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"
import { Plugin } from "@opencode/plugin"

const REQUIRED_ENV = ["CONFLUENCE_URL", "CONFLUENCE_EMAIL", "CONFLUENCE_API_TOKEN"] as const

/**
 * OpenCode may already load `.opencode/.env` into the process environment.
 * The fallback keeps the plugin working in environments where it does not
 * (e.g. a fresh clone started from another directory).
 */
function loadDotEnvFallback() {
    const pluginDir = dirname(fileURLToPath(import.meta.url))
    const candidates = [
        join(process.cwd(), ".opencode", ".env"),
        join(process.cwd(), ".env"),
        join(pluginDir, "..", ".env")
    ]

    for (const file of candidates) {
        let content: string
        try {
            content = readFileSync(file, "utf8")
        } catch {
            continue
        }

        for (const rawLine of content.split(/\r?\n/)) {
            const line = rawLine.trim()
            if (!line || line.startsWith("#")) continue

            const separator = line.indexOf("=")
            if (separator <= 0) continue

            const key = line.slice(0, separator).trim()
            let value = line.slice(separator + 1).trim()
            if (
                (value.startsWith('"') && value.endsWith('"')) ||
                (value.startsWith("'") && value.endsWith("'"))
            ) {
                value = value.slice(1, -1)
            }

            if (process.env[key] === undefined) process.env[key] = value
        }
    }
}

function confluenceEnv() {
    if (REQUIRED_ENV.some((key) => !process.env[key])) loadDotEnvFallback()

    const baseUrl = process.env.CONFLUENCE_URL?.replace(/\/+$/, "")
    const email = process.env.CONFLUENCE_EMAIL
    const token = process.env.CONFLUENCE_API_TOKEN

    if (!baseUrl || !email || !token) {
        throw new Error(
            "Не заданы переменные окружения Confluence: CONFLUENCE_URL, CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN. " +
                "Заполните .opencode/.env (шаблон — .opencode/.env.example)."
        )
    }

    return {
        baseUrl,
        auth: Buffer.from(`${email}:${token}`).toString("base64")
    }
}

export default Plugin.define({
    id: "confluence",

    async setup(ctx) {
        await ctx.tool.transform((editor) => {
            editor.add({
                name: "confluence_get_page",
                description: "Получить страницу Confluence по pageId",
                input: {
                    type: "object",
                    properties: {
                        pageId: { type: "string", minLength: 1 }
                    },
                    required: ["pageId"],
                    additionalProperties: false
                },
                options: { codemode: true },
                execute: async (input, context) => {
                    const { pageId } = input as { pageId: string }
                    const { baseUrl, auth } = confluenceEnv()

                    const response = await fetch(
                        `${baseUrl}/wiki/api/v2/pages/${encodeURIComponent(pageId)}?body-format=storage`,
                        {
                            method: "GET",
                            headers: {
                                Authorization: `Basic ${auth}`,
                                Accept: "application/json"
                            },
                            signal: context.signal
                        }
                    )

                    if (!response.ok) {
                        throw new Error(
                            `Confluence API error: ${response.status} ${response.statusText}`
                        )
                    }

                    return { content: JSON.stringify(await response.json()) }
                }
            })
        })
    }
})
