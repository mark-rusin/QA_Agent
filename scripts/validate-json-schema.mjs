#!/usr/bin/env node
import { readFileSync } from "node:fs"
import { validateAgainstSchema } from "./lib/artifacts.mjs"

const [, , schemaPath, dataPath] = process.argv
if (!schemaPath || !dataPath) {
    console.error("usage: node scripts/validate-json-schema.mjs <schema.json> <data.json>")
    process.exit(2)
}

function readJson(path) {
    return JSON.parse(readFileSync(path, "utf8").replace(/^\uFEFF/, ""))
}

try {
    const schema = readJson(schemaPath)
    const data = readJson(dataPath)
    const errors = validateAgainstSchema(schema, data)
    if (errors.length) {
        console.error(errors.join("\n"))
        process.exit(1)
    }
    console.log("JSON Schema validation: OK")
} catch (error) {
    console.error(error.message)
    process.exit(1)
}
