#!/usr/bin/env node
/**
 * validate_security — проверка security_review.json (ART-SECURITY) по схеме
 * .opencode/schemas/security-review.schema.json.
 *
 *   node scripts/validate_security.js <security_review.json | runDir>
 *
 * Код выхода: 0 — валиден, 1 — ошибки валидации, 2 — ошибка использования/входа.
 */
import { existsSync, statSync } from "node:fs"
import { join } from "node:path"
import { readJson, readSchema, validateAgainstSchema } from "./lib/artifacts.mjs"

const SCHEMA_NAME = "security-review.schema.json"
const ARTIFACT_NAME = "security_review.json"

const [, , target] = process.argv

function fail(message) {
    console.error(`✗ ${message}`)
    process.exit(2)
}

if (!target) fail("использование: node scripts/validate_security.js <security_review.json | runDir>")

let dataPath = target
if (existsSync(target) && statSync(target).isDirectory()) {
    dataPath = join(target, ARTIFACT_NAME)
}
if (!existsSync(dataPath)) fail(`файл не найден: ${dataPath}`)

let schema
let data
try {
    schema = readSchema(SCHEMA_NAME)
} catch (error) {
    fail(error.message)
}
try {
    data = readJson(dataPath)
} catch (error) {
    console.error(`✗ ${dataPath}: невалидный JSON — ${error.message}`)
    process.exit(1)
}

const errors = validateAgainstSchema(schema, data)
if (errors.length) {
    console.error(`✗ ${ARTIFACT_NAME} не соответствует схеме ${SCHEMA_NAME}:`)
    for (const message of errors) console.error(`  - ${message}`)
    process.exit(1)
}

console.log(`✓ ${ARTIFACT_NAME} валиден по схеме ${SCHEMA_NAME} (status=${data.status})`)
process.exit(0)
