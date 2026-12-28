// Offline parity helper for parity.py. Only invented cases and aggregate results cross the pipe.
"use strict";
const fs = require("node:fs");
const vm = require("node:vm");
const readline = require("node:readline");
const realm = {window: Object.create(null), console: undefined};
vm.runInNewContext(fs.readFileSync(process.argv[2], "utf8"), realm);
const keys = Object.keys(realm.window);
if (keys.length !== 1 || keys[0] !== "sameEyeAudit" || typeof realm.window.sameEyeAudit !== "function")
  throw new Error("Expected a single window.sameEyeAudit export.");
const audit = realm.window.sameEyeAudit;
const input = readline.createInterface({input: process.stdin, crlfDelay: Infinity});
input.on("line", line => {
  const args = JSON.parse(line);
  let response;
  try {
    response = {ok: true, result: audit(...args)};
  } catch (error) {
    if (error.name !== "Error" || typeof error.message !== "string" || !error.message)
      throw new Error("Expected a plain Error with a safe message.");
    response = {ok: false, message: error.message};
  }
  process.stdout.write(JSON.stringify(response) + "\n");
});
