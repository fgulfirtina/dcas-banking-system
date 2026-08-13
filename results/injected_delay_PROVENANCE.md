# Provenance — `injected_delay_windows.csv` and `injected_delay_attack.csv`

**These two files are a CALIBRATED SUBSTITUTE. They are NOT a public-SMTP measurement.**

This file exists because that statement used to live as a leading `#` comment line inside
the two CSVs themselves. No other observation file in the package carries one, and a bare
`csv.DictReader` silently takes such a line as the header — it did, the first time the
pre-registration generator read the file. The two CSVs are now in exactly the same format
as every other observation file in `results/`: one header row, then data. The provenance
statement moved here, unchanged in substance (`deviations.md` R9).

The same statement is *also* carried per row, in three columns of both files, so it cannot
be lost by reading the data alone:

| column | value | meaning |
|---|---|---|
| `environment` | `local_sink_injected_delay` | not `public_smtp`, and not the plain `local_sink` of Experiment C |
| `substitute_for` | `public_smtp` | the arm these rows stand in for |
| `injected_delay_ms` | `2131` | the artificial delay; `0` is the shipped default and every other run in the package has it |

## The banner text, as it stood in each file

`injected_delay_windows.csv` (STEP 1, the validity check — 20 windows):

> CALIBRATED SUBSTITUTE -- NOT a public-SMTP measurement. Loopback SMTP sink with a
> 2131 ms artificial delay injected SERVER-SIDE at javaMailSender.send() in the request
> path (dcas.experiment.mail-send-delay-ms), the same call site, the same synchronous
> mechanism and the same DCAS_EMAIL_SEND_MS marker on which the real public-SMTP
> p50 = 2.131 s was measured; only the SOURCE of the latency is simulated. Substitutes
> for the public_smtp arm that the provider quota made unrunnable
> (results/deviations.md D2).

`injected_delay_attack.csv` (STEP 3, the attack — 50 trials per cell):

> CALIBRATED SUBSTITUTE -- NOT a public-SMTP measurement. Loopback SMTP sink with a
> 2131 ms artificial delay injected SERVER-SIDE at javaMailSender.send() in the request
> path (dcas.experiment.mail-send-delay-ms), the same call site and the same synchronous
> mechanism on which the real public-SMTP p50 = 2.131 s was measured; only the SOURCE of
> the latency is simulated. These rows substitute for the public_smtp STEP B cells that
> the provider quota made unrunnable (results/deviations.md D2); they do NOT replace a
> measurement on a real public relay.

## What the substitution does and does not buy

The mechanism is real and the source of the latency is simulated: the delay is a
`Thread.sleep` inside `EmailService.sendEmail`, immediately before `javaMailSender.send()`,
so it blocks the POST request path exactly where the real Gmail submission blocked and is
timed by the same `DCAS_EMAIL_SEND_MS` marker. There is no TCP connect, no STARTTLS
handshake, no AUTH, no provider-side queueing and none of the variance those contribute,
and there is no sleep on the attacker side. Results taken from these files are evidence
about the model **at a 2.24 s round time**; they are not evidence about Gmail.

Full statement, including the STEP 1 validity check the substitution had to pass before
any attack trial was run, the pre-registration boundary, and the interval-inversion that
shows how weak the ω = 1700 cell is at n = 50: `results/deviations.md` D2 and
`results/model_corrections.md` §9.8.

Anything reading these two files must therefore state the substitution when it reports
their numbers. Readers no longer need to skip `#` lines to parse them.
