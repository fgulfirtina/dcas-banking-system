package org.otp.dcas_banking_system.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Server-computed design-space table logged at startup (Phase 2 deliverable).
 * Emits an m-FIXED grid (m=2, m=3, m=4 separately) plus the aggregate, so the
 * m tradeoff is visible: for each (segmentPolicy x L): |Omega|, TSW support,
 * deadChars, functional recovery E[k]_functional (targets the SUPPORT set, so
 * always FINITE), and per-session entropy H(m). Feeds Figure 2 and Eq. 12.
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class ExperimentStartupLogger implements ApplicationRunner {

    private static final int[] SWEEP_TSW_LENGTHS = {6, 8, 10};
    private static final int EK_TRIALS = 100_000;

    private final DcasExperimentProperties props;
    private final RuleSpaceCalculator ruleSpace;
    private final LeakageAnalyzer leakage;

    /** rows accumulated for results/design_space.csv (feeds Figure 2) */
    private final List<String> csvRows = new ArrayList<>();

    @Override
    public void run(ApplicationArguments args) {
        if (!props.isLogOmegaGridAtStartup()) return;
        int alpha = props.getTswAlphabet().size();
        long seed = props.getSeed();
        log.info("===== DCAS DESIGN-SPACE TABLE (server-computed) =====");
        log.info("tswAlphabet={}({}), E[k] trials={}, seed={}. E[k]_functional targets the SUPPORT set (finite).",
                props.getTswAlphabet(), alpha, EK_TRIALS, seed);

        csvRows.clear();
        csvRows.add("policy,tswLength,m,omega,supportSize,deadChars,ekFunctional,hBits,alphabet");
        logGrid(List.of(2), "m=2", "2", alpha, seed);
        logGrid(List.of(3), "m=3", "3", alpha, seed);
        logGrid(List.of(4), "m=4", "4", alpha, seed);
        logGrid(List.of(2, 3, 4), "m={2,3,4} aggregate", "agg", alpha, seed);

        log.info("===== END DESIGN-SPACE TABLE =====");
        writeCsv();
    }

    private void writeCsv() {
        try {
            Path p = Path.of("results", "design_space.csv");
            Files.createDirectories(p.getParent());
            Files.write(p, String.join("\n", csvRows).concat("\n").getBytes());
            log.info("Wrote {} ({} data rows)", p.toAbsolutePath(), csvRows.size() - 1);
        } catch (IOException e) {
            log.warn("Could not write design_space.csv: {}", e.getMessage());
        }
    }

    private void logGrid(List<Integer> ms, String label, String mTag, int alpha, long seed) {
        log.info("----- GRID {} -----", label);
        log.info(String.format("%-14s %3s | %7s | %4s | %-24s %5s | %-10s | %s",
                "policy", "L", "|Omega|", "supp", "support(1-based)", "dead", "E[k]_func", "H(m)"));
        for (SegmentPolicy policy : SegmentPolicy.values()) {
            for (int L : SWEEP_TSW_LENGTHS) {
                List<Integer> vms = RuleSpaceCalculator.validMValues(ms, L);
                if (vms.isEmpty()) continue;
                long omega = ruleSpace.omega(policy, ms, L);
                var support = leakage.supportSet(policy, ms, L);
                int dead = leakage.deadChars(policy, ms, L);
                var ek = leakage.expectedKFunctional(policy, ms, L, EK_TRIALS, seed);
                StringBuilder hm = new StringBuilder();
                for (int m : vms) hm.append(String.format("m%d=%.1f ", m, leakage.entropyBits(m, alpha)));
                log.info(String.format("%-14s %3d | %7d | %4d | %-24s %5d | %10.2f | %s",
                        policy, L, omega, support.size(), oneBased(support), dead,
                        ek.mean(), hm.toString().trim()));

                String hBits = (ms.size() == 1)
                        ? String.format(Locale.US, "%.2f", leakage.entropyBits(ms.get(0), alpha)) : "";
                csvRows.add(String.format(Locale.US, "%s,%d,%s,%d,%d,%d,%.4f,%s,%s",
                        policy, L, mTag, omega, support.size(), dead, ek.mean(), hBits,
                        props.getTswAlphabet()));
            }
        }
    }

    private static String oneBased(java.util.Collection<Integer> zeroBased) {
        List<Integer> one = new java.util.ArrayList<>();
        for (int i : zeroBased) one.add(i + 1);
        return one.toString();
    }
}
