# Quantum_Structured_Lattices V2



# =====================================================================
# Quantum_Structured_Lattices_V2.py
# =====================================================================
#
# STRUCTURED LATTICES
#
# QUANTUM V2
#
# Quantum Cyclic Lattice
# Dual Quantum Memory
# Hamiltonian Quantum Evolution
# Coherent Historical Phase Encoding
# Modular Joint Distribution
# Exact Modular Partition
# Exact Modular MAP
#
# NO CLASSICAL ML
# NO REGRESSION
# NO EM
# NO ADAM
# NO RIDGE
# NO RANDOM SAMPLING
#
# LOTO 7/39
# Python 3.11.13
# Qiskit 1.4.4
# Apple M1 Pro 16 GB RAM
#
# =====================================================================


import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import random
import math
import re
import hashlib
import itertools

from pathlib import Path

import numpy as np

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.quantum_info import Operator
from qiskit.circuit.library import HamiltonianGate
from qiskit.circuit.library import DiagonalGate


random.seed(39)
np.random.seed(39)


# =====================================================================
# CSV FAJLOVI
# =====================================================================



FILES = (
    Path("/Users/4c/Desktop/GHQ/data/loto7_4740_k101.csv"),
    Path("/Users/4c/Desktop/GHQ/data/loto7_4740_k101_loto_2992.csv"),
    Path("/Users/4c/Desktop/GHQ/data/loto7_4740_k101_loto_plus_1748.csv"),
)



# =====================================================================
# KONFIGURACIJA
# =====================================================================

N = 39
K = 7

QUBITS = 6
DIMENSION = 64

MAX_RUN = 4

EPS = 1.0e-14

DETAILS = False
RUN_INTERNAL_CHECKS = True

LINE = "=" * 66

CONFIGURATIONS = (
    (0.00030, 0.071, 0.113),
    (0.00060, 0.127, 0.181),
    (0.00120, 0.193, 0.257),
    (0.00240, 0.271, 0.337),
)

NUMBERS = np.arange(
    1,
    N + 1,
    dtype=np.int64
)

RESIDUES = np.arange(
    N,
    dtype=np.int64
)


def require(condition, message):

    if not condition:
        raise RuntimeError(message)


def resolve_files():

    if all(p.is_file() for p in FILES):
        return FILES

    if all(p.is_file() for p in ALTERNATIVE_FILES):
        return ALTERNATIVE_FILES

    raise FileNotFoundError(
        "Nije pronadjena kompletna grupa CSV fajlova."
    )


def maximum_run(combination):

    current = 0
    longest = 0
    previous = -2

    for value in sorted(combination):

        current = current + 1 if value == previous + 1 else 1

        previous = value

        longest = max(longest, current)

    return longest


def load_csv(path):

    rows = []

    with path.open("r", encoding="utf-8-sig") as handle:

        for line_number, raw in enumerate(handle, 1):

            line = raw.strip().replace('"', "")

            if not line:
                continue

            parts = [
                item
                for item in re.split(r"[,;\s|]+", line)
                if item
            ]

            if len(parts) != K:

                raise ValueError(
                    f"{path.name}, red {line_number}: ocekujem 7 brojeva."
                )

            values = tuple(sorted(map(int, parts)))

            if (
                len(set(values)) != K
                or min(values) < 1
                or max(values) > N
            ):

                raise ValueError(
                    f"{path.name}, red {line_number}: neispravna kombinacija."
                )

            rows.append(values)

    require(
        len(rows) >= 150,
        "Nedovoljno istorijskih kola."
    )

    draws = np.asarray(
        rows,
        dtype=np.int64
    )

    encoded = np.zeros(
        (len(draws), N),
        dtype=np.uint8
    )

    encoded[
        np.arange(len(draws))[:, None],
        draws - 1
    ] = 1

    return encoded


# =====================================================================
# MODULARNA GEOMETRIJA
# =====================================================================
#
# Prvi kvantni registar:
#
#     39 pozicija pojedinacnih brojeva.
#
# Drugi kvantni registar:
#
#     39 mogucih ostataka zbira sedmorke.
#
# R(C) = suma brojeva modulo 39.
#
# Svi ostaci ostaju dozvoljeni.
#
# Ne postoji filter zbira.
#
# =====================================================================

def modular_residues(encoded):

    return (
        encoded.astype(np.int64) @ NUMBERS
    ) % N


# =====================================================================
# CIKLICNI HAMILTONIJAN
# =====================================================================
#
# S je operator pomaka:
#
#     S|j> = |j+1 modulo 39>
#
# H =
#
#     a(S + S^dagger)
#     +
#     b(S^d + S^(-d))
#
# Kvantna evolucija:
#
#     U(t) = exp(-i t H)
#
# Qiskit HamiltonianGate direktno generise
# unitarni propagator.
#
# Pozicije od 39 do 63 ostaju izolovane.
#
# =====================================================================

def cyclic_hamiltonian(second_shift, second_strength):

    hamiltonian = np.zeros(
        (DIMENSION, DIMENSION),
        dtype=np.complex128
    )

    for index in range(N):

        first = (
            index + 1
        ) % N

        second = (
            index + second_shift
        ) % N

        hamiltonian[index, first] += 0.5

        hamiltonian[first, index] += 0.5

        hamiltonian[index, second] += second_strength

        hamiltonian[second, index] += second_strength

    require(
        np.allclose(
            hamiltonian,
            hamiltonian.conj().T,
            atol=1.0e-12
        ),
        "Hamiltonijan nije hermitski."
    )

    return hamiltonian


def quantum_propagator(hamiltonian, time):

    circuit = QuantumCircuit(
        QUBITS
    )

    circuit.append(
        HamiltonianGate(
            hamiltonian,
            float(time)
        ),
        list(range(QUBITS))
    )

    operator = np.asarray(
        Operator(circuit).data,
        dtype=np.complex128
    )

    require(
        np.allclose(
            operator.conj().T @ operator,
            np.eye(DIMENSION),
            atol=1.0e-9,
            rtol=0.0
        ),
        "Qiskit propagator nije unitaran."
    )

    require(
        np.max(
            np.abs(operator[N:, :N])
        ) < 1.0e-10,
        "Kvantna evolucija napusta aktivnu resetku."
    )

    return operator[:N, :N].copy()


# =====================================================================
# POCETNO KVANTNO STANJE
# =====================================================================

def initial_quantum_state():

    amplitudes = np.zeros(
        DIMENSION,
        dtype=np.complex128
    )

    amplitudes[:N] = (
        1.0 / math.sqrt(N)
    )

    circuit = QuantumCircuit(
        QUBITS
    )

    circuit.initialize(
        amplitudes,
        list(range(QUBITS))
    )

    state = Statevector.from_instruction(
        circuit
    )

    result = np.asarray(
        state.data[:N],
        dtype=np.complex128
    ).copy()

    require(
        abs(np.linalg.norm(result) - 1.0) < 1.0e-10,
        "Pocetno kvantno stanje nije normalizovano."
    )

    return result


# =====================================================================
# DUALNA KVANTNA MEMORIJA
# =====================================================================
#
# Istorijski prelaz:
#
#     prethodno kolo -> posmatrano kolo
#
# Prvi registar:
#
#     fazni upis promene pojedinacnih clanova
#     i njihove ciklicne interakcije.
#
# Drugi registar:
#
#     fazni upis modularnog ostatka
#     i pomaka izmedju uzastopnih ostataka.
#
# Svaki korak je proizvod dijagonalne unitarne
# fazne operacije i Qiskit propagatora.
#
# =====================================================================

class QuantumLatticeMemory:

    def __init__(self, configuration):

        self.configuration = configuration

        (
            self.strength,
            self.first_time,
            self.second_time
        ) = configuration

        self.first_hamiltonian = cyclic_hamiltonian(
            5,
            0.17
        )

        self.second_hamiltonian = cyclic_hamiltonian(
            13,
            0.23
        )

        self.first_operator = quantum_propagator(
            self.first_hamiltonian,
            self.first_time
        )

        self.second_operator = quantum_propagator(
            self.second_hamiltonian,
            self.second_time
        )

        initial = initial_quantum_state()

        self.first = initial.copy()

        self.second = initial.copy()

        self.transitions = 0

    def phase_vectors(
        self,
        previous,
        observed,
        previous_residue,
        current_residue
    ):

        previous = previous.astype(
            np.float64
        )

        observed = observed.astype(
            np.float64
        )

        difference = (
            observed - previous
        )

        interaction = (
            observed * np.roll(previous, 1)
            + observed * np.roll(previous, -1)
        )

        first_signal = (
            observed
            + 0.43 * difference
            + 0.31 * interaction
        )

        first_phase = (
            self.strength * first_signal
        )

        second_signal = np.zeros(
            N,
            dtype=np.float64
        )

        shift = (
            int(current_residue)
            - int(previous_residue)
        ) % N

        second_signal[
            int(current_residue)
        ] += 1.0

        second_signal[shift] += 0.61

        second_signal[
            int(previous_residue)
        ] -= 0.29

        second_phase = (
            1.30 * self.strength * second_signal
        )

        return (
            first_phase,
            second_phase
        )

    def normalize(self):

        first_norm = float(
            np.linalg.norm(self.first)
        )

        second_norm = float(
            np.linalg.norm(self.second)
        )

        require(
            abs(first_norm - 1.0) < 1.0e-8
            and abs(second_norm - 1.0) < 1.0e-8,
            "Evolucija kvantne memorije ne cuva normu."
        )

        self.first /= first_norm

        self.second /= second_norm

    def update(
        self,
        previous,
        observed,
        previous_residue,
        current_residue
    ):

        first_phase, second_phase = self.phase_vectors(
            previous,
            observed,
            previous_residue,
            current_residue
        )

        # Egzaktna dijagonalna kvantna fazna operacija.

        self.first *= np.exp(
            1j * first_phase
        )

        self.second *= np.exp(
            1j * second_phase
        )

        # Qiskit HamiltonianGate propagatori.
        #
        # Kompajlirani operatori primenjuju se na
        # aktivni podprostor od 39 amplituda.

        self.first = np.einsum(
            "ij,j->i",
            self.first_operator,
            self.first
        )

        self.second = np.einsum(
            "ij,j->i",
            self.second_operator,
            self.second
        )

        self.transitions += 1

        if self.transitions % 128 == 0:

            self.normalize()

    def predict(self):

        first_born = np.abs(
            self.first
        ) ** 2

        second_born = np.abs(
            self.second
        ) ** 2

        require(
            abs(first_born.sum() - 1.0) < 1.0e-8,
            "Prva Bornova raspodela nije normalizovana."
        )

        require(
            abs(second_born.sum() - 1.0) < 1.0e-8,
            "Druga Bornova raspodela nije normalizovana."
        )

        # Skaliranje zajednickom konstantom ne menja
        # uslovnu raspodelu sedmorki.

        local = np.maximum(
            N * first_born,
            EPS
        )

        modular = np.maximum(
            N * second_born,
            EPS
        )

        return local, modular


# =====================================================================
# HRONOLOSKO KVANTNO UCENJE
# =====================================================================

def run_sequence(
    encoded,
    configuration,
    start_scoring,
    stop_transition
):

    require(
        0 <= start_scoring < stop_transition <= len(encoded) - 1,
        "Neispravan istorijski interval."
    )

    model = QuantumLatticeMemory(
        configuration
    )

    residues = modular_residues(
        encoded
    )

    size = (
        stop_transition
        - start_scoring
    )

    local = np.empty(
        (size, N),
        dtype=np.float64
    )

    modular = np.empty_like(
        local
    )

    for position in range(stop_transition):

        if position >= start_scoring:

            destination = (
                position - start_scoring
            )

            # Predikcija pre stvarnog narednog rezultata.

            local[destination], modular[destination] = (
                model.predict()
            )

        # Stvarni rezultat sada menja kvantnu memoriju.

        model.update(
            encoded[position],
            encoded[position + 1],
            residues[position],
            residues[position + 1]
        )

    model.normalize()

    require(
        model.transitions == stop_transition,
        "Nisu obradjeni svi istorijski prelazi."
    )

    return local, modular, model


# =====================================================================
# ZAJEDNICKA MODULARNA RASPODELA
# =====================================================================
#
# Za sedmorku C:
#
# F(C) =
#
#     Q[sum(C) modulo 39]
#     *
#     proizvod_i P[i]
#
# P dolazi iz prve kvantne memorije.
# Q dolazi iz druge kvantne memorije.
#
# Modularna komponenta povezuje svih sedam brojeva.
#
# =====================================================================

def modular_partition(
    local,
    modular,
    cardinality=K
):

    local = np.atleast_2d(
        np.asarray(local, dtype=np.float64)
    )

    modular = np.atleast_2d(
        np.asarray(modular, dtype=np.float64)
    )

    batch, width = local.shape

    modulus = modular.shape[1]

    require(
        len(modular) == batch,
        "Neuskladjene modularne raspodele."
    )

    dp = np.zeros(
        (
            batch,
            cardinality + 1,
            modulus
        ),
        dtype=np.float64
    )

    dp[:, 0, 0] = 1.0

    for index in range(width):

        number = index + 1

        upper = min(
            index + 1,
            cardinality
        )

        shifted = np.roll(
            dp[:, :upper, :],
            shift=number % modulus,
            axis=2
        )

        dp[:, 1:upper + 1, :] += (
            shifted
            * local[:, index, None, None]
        )

    result = np.sum(
        dp[:, cardinality, :] * modular,
        axis=1
    )

    require(
        np.all(np.isfinite(result))
        and np.all(result > 0.0),
        "Neispravna modularna normalizacija."
    )

    return result


# =====================================================================
# NEGATIVE LOG LIKELIHOOD
# =====================================================================

def score_sequence(
    local,
    modular,
    targets
):

    require(
        local.shape == targets.shape,
        "Predikcije i ciljevi nisu poravnati."
    )

    residues = modular_residues(
        targets
    )

    selected_modular = modular[
        np.arange(len(targets)),
        residues
    ]

    log_joint = (
        np.sum(
            targets * np.log(local),
            axis=1
        )
        + np.log(selected_modular)
    )

    normalizer = modular_partition(
        local,
        modular
    )

    log_probability = (
        log_joint - np.log(normalizer)
    )

    require(
        np.all(np.isfinite(log_probability))
        and np.all(log_probability <= 1.0e-8),
        "Neispravna verovatnoca kombinacije."
    )

    return -float(
        log_probability.mean()
    )


# =====================================================================
# EXACT MODULAR MAP
# =====================================================================
#
# Stanje:
#
#     k = broj izabranih clanova
#     r = trenutni ostatak zbira
#     u = duzina uzastopnog niza
#
# Prelazi:
#
#     broj nije izabran
#     broj jeste izabran
#
# Zavrsni kvantni faktor Q[r] dodaje se tek
# nakon izbora trazenog kardinaliteta.
#
# =====================================================================

def exact_modular_map(
    local,
    modular,
    cardinality=K
):

    width = len(local)

    modulus = len(modular)

    log_local = np.log(local)

    log_modular = np.log(modular)

    states = {
        (0, 0, 0): (
            0.0,
            tuple()
        )
    }

    for index in range(width):

        number = index + 1

        remaining = width - number

        updated = {}

        for (
            count,
            residue,
            run
        ), (
            score,
            combination
        ) in states.items():

            # Broj nije izabran.

            if count + remaining >= cardinality:

                key = (
                    count,
                    residue,
                    0
                )

                old = updated.get(key)

                if (
                    old is None
                    or score > old[0]
                    or (
                        score == old[0]
                        and combination < old[1]
                    )
                ):

                    updated[key] = (
                        score,
                        combination
                    )

            # Broj jeste izabran.

            if count >= cardinality:
                continue

            if run >= MAX_RUN:
                continue

            if count + 1 + remaining < cardinality:
                continue

            new_residue = (
                residue + number
            ) % modulus

            key = (
                count + 1,
                new_residue,
                run + 1
            )

            new_score = (
                score + float(log_local[index])
            )

            selected = (
                combination + (number,)
            )

            old = updated.get(key)

            if (
                old is None
                or new_score > old[0]
                or (
                    new_score == old[0]
                    and selected < old[1]
                )
            ):

                updated[key] = (
                    new_score,
                    selected
                )

        states = updated

    candidates = []

    for (
        count,
        residue,
        run
    ), (
        score,
        combination
    ) in states.items():

        if count != cardinality:
            continue

        candidates.append((
            score + float(log_modular[residue]),
            combination,
            residue
        ))

    require(
        bool(candidates),
        "Nema dozvoljenog modularnog maksimuma."
    )

    return min(
        candidates,
        key=lambda item: (
            -item[0],
            item[1]
        )
    )


# =====================================================================
# DIREKTNA PROVERA QISKIT KVANTNE EVOLUCIJE
# =====================================================================

def check_direct_quantum_evolution():

    configuration = CONFIGURATIONS[2]

    model = QuantumLatticeMemory(
        configuration
    )

    previous = np.zeros(
        N,
        dtype=np.uint8
    )

    observed = np.zeros_like(
        previous
    )

    previous[[0, 3, 8, 12, 17, 23, 30]] = 1

    observed[[2, 5, 9, 16, 22, 28, 38]] = 1

    first_residue = int(
        previous @ NUMBERS
    ) % N

    second_residue = int(
        observed @ NUMBERS
    ) % N

    phase_a, phase_b = model.phase_vectors(
        previous,
        observed,
        first_residue,
        second_residue
    )

    model.update(
        previous,
        observed,
        first_residue,
        second_residue
    )

    for phase, hamiltonian, time, actual in (

        (
            phase_a,
            model.first_hamiltonian,
            model.first_time,
            model.first
        ),

        (
            phase_b,
            model.second_hamiltonian,
            model.second_time,
            model.second
        )

    ):

        initial = np.zeros(
            DIMENSION,
            dtype=np.complex128
        )

        initial[:N] = 1.0 / math.sqrt(N)

        diagonal = np.ones(
            DIMENSION,
            dtype=np.complex128
        )

        diagonal[:N] = np.exp(
            1j * phase
        )

        circuit = QuantumCircuit(
            QUBITS
        )

        circuit.initialize(
            initial,
            list(range(QUBITS))
        )

        circuit.append(
            DiagonalGate(diagonal),
            list(range(QUBITS))
        )

        circuit.append(
            HamiltonianGate(
                hamiltonian,
                time
            ),
            list(range(QUBITS))
        )

        result = Statevector.from_instruction(
            circuit
        ).data

        require(
            np.max(np.abs(result[N:])) < 1.0e-9,
            "Masa izvan modularne resetke."
        )

        overlap = abs(
            np.vdot(
                result[:N],
                actual
            )
        )

        require(
            abs(overlap - 1.0) < 1.0e-8,
            "Kompajlirana evolucija se ne slaze sa Qiskit kolom."
        )


# =====================================================================
# PROVERA HRONOLOGIJE
# =====================================================================

def check_causality():

    encoded = np.zeros(
        (32, N),
        dtype=np.uint8
    )

    for row in range(len(encoded)):

        positions = (
            np.arange(K)
            + 3 * row
        ) % N

        encoded[row, positions] = 1

    changed = encoded.copy()

    changed[18:] = np.roll(
        changed[18:],
        shift=5,
        axis=1
    )

    config = CONFIGURATIONS[2]

    first_a, first_b, _ = run_sequence(
        encoded,
        config,
        0,
        31
    )

    second_a, second_b, _ = run_sequence(
        changed,
        config,
        0,
        31
    )

    require(
        np.allclose(
            first_a[:18],
            second_a[:18],
            atol=1.0e-11,
            rtol=0.0
        ),
        "Buduci rezultat utice na prvu memoriju."
    )

    require(
        np.allclose(
            first_b[:18],
            second_b[:18],
            atol=1.0e-11,
            rtol=0.0
        ),
        "Buduci rezultat utice na drugu memoriju."
    )

    require(
        np.max(
            np.abs(first_a[19:] - second_a[19:])
        ) > 1.0e-10,
        "Kvantna memorija ne reaguje na istoriju."
    )


# =====================================================================
# PROVERA NORMALIZACIJE I MAP
# =====================================================================

def check_modular_distribution():

    width = 12

    modulus = 12

    cardinality = 5

    local = np.linspace(
        0.61,
        1.32,
        width
    )

    modular = np.array([
        0.71, 1.32, 0.83, 1.19,
        0.96, 0.61, 1.41, 0.76,
        1.08, 1.21, 0.92, 1.16
    ])

    calculated = float(
        modular_partition(
            local,
            modular,
            cardinality
        )[0]
    )

    brute_partition = 0.0

    brute_best = -math.inf

    for combination in itertools.combinations(
        range(1, width + 1),
        cardinality
    ):

        indices = np.asarray(
            combination
        ) - 1

        residue = sum(combination) % modulus

        mass = (
            np.prod(local[indices])
            * modular[residue]
        )

        brute_partition += mass

        if maximum_run(combination) <= MAX_RUN:

            brute_best = max(
                brute_best,
                math.log(mass)
            )

    require(
        math.isclose(
            calculated,
            brute_partition,
            rel_tol=1.0e-10,
            abs_tol=1.0e-10
        ),
        "Modularna normalizacija nije ispravna."
    )

    score, combination, residue = exact_modular_map(
        local,
        modular,
        cardinality
    )

    require(
        abs(score - brute_best) < 1.0e-10,
        "Modularni MAP se ne slaze sa enumeracijom."
    )

    require(
        sum(combination) % modulus == residue,
        "Neispravan modularni ostatak."
    )


def check_boundaries():

    local = np.ones(N)

    modular = np.ones(N)

    calculated = float(
        modular_partition(
            local,
            modular,
            K
        )[0]
    )

    require(
        abs(
            calculated - math.comb(N, K)
        ) < 1.0e-7,
        "Neispravan kombinatorni granicni slucaj."
    )

    empty = float(
        modular_partition(
            local,
            modular,
            0
        )[0]
    )

    full = float(
        modular_partition(
            local,
            modular,
            N
        )[0]
    )

    require(
        abs(empty - 1.0) < 1.0e-12,
        "Neispravan nulti kardinalitet."
    )

    require(
        abs(full - 1.0) < 1.0e-12,
        "Neispravan puni kardinalitet."
    )


def internal_checks():

    check_direct_quantum_evolution()

    check_causality()

    check_modular_distribution()

    check_boundaries()


# =====================================================================
# OBRADA JEDNOG CSV FAJLA
# =====================================================================

def process_dataset(path):

    print()

    print(
        path.name,
        flush=True
    )

    encoded = load_csv(path)

    n = len(encoded) - 1

    train_end = int(
        n * 0.70
    )

    validation_end = int(
        n * 0.85
    )

    best_config = None

    best_nll = math.inf

    # =============================================================
    # 1. HRONOLOSKA VALIDACIJA
    # =============================================================

    validation_targets = encoded[
        train_end + 1:validation_end + 1
    ]

    for configuration in CONFIGURATIONS:

        local, modular, _ = run_sequence(
            encoded,
            configuration,
            train_end,
            validation_end
        )

        nll = score_sequence(
            local,
            modular,
            validation_targets
        )

        if nll < best_nll:

            best_nll = nll

            best_config = configuration

    require(
        best_config is not None,
        "Validacija nije izabrala konfiguraciju."
    )

    print(
        f"VALIDACIJA | NLL {best_nll:.8f}",
        flush=True
    )

    # =============================================================
    # 2. NEZAVISNI HRONOLOSKI TEST
    # =============================================================

    local, modular, final_model = run_sequence(
        encoded,
        best_config,
        validation_end,
        n
    )

    test_targets = encoded[
        validation_end + 1:
    ]

    test_nll = score_sequence(
        local,
        modular,
        test_targets
    )

    print(
        f"TEST       | NLL {test_nll:.8f}",
        flush=True
    )

    # =============================================================
    # 3. ZAVRSNA KVANTNA MEMORIJA
    # =============================================================

    require(
        final_model.transitions == n,
        "Nisu obradjeni svi istorijski prelazi."
    )

    final_model.normalize()

    next_local, next_modular = final_model.predict()

    # =============================================================
    # 4. NEXT
    # =============================================================

    normalizer = float(
        modular_partition(
            next_local,
            next_modular
        )[0]
    )

    score, combination, residue = exact_modular_map(
        next_local,
        next_modular
    )

    require(
        len(combination) == K
        and len(set(combination)) == K
        and min(combination) >= 1
        and max(combination) <= N
        and maximum_run(combination) <= MAX_RUN,
        "Neispravan NEXT rezultat."
    )

    selected = np.asarray(
        combination
    ) - 1

    direct = (
        np.log(next_local[selected]).sum()
        + math.log(next_modular[sum(combination) % N])
    )

    require(
        abs(score - direct) < 1.0e-9,
        "MAP i direktna masa nisu jednake."
    )

    require(
        sum(combination) % N == residue,
        "Pogresno dekodirana modularna klasa."
    )

    log_probability = (
        score - math.log(normalizer)
    )

    require(
        log_probability <= 1.0e-9,
        "NEXT verovatnoca veca je od jedan."
    )

    print(
        "NEXT       | "
        + " ".join(f"{x:02d}" for x in combination),
        flush=True
    )

    if DETAILS:

        print(f"Istorijski prelazi: {n}")

        print(f"Phase strength: {best_config[0]}")

        print(f"Evolution A: {best_config[1]}")

        print(f"Evolution B: {best_config[2]}")

        print(f"Modularni ostatak: {residue}")

        print(
            f"Raspon prve memorije: {np.ptp(next_local):.10f}"
        )

        print(
            f"Raspon druge memorije: {np.ptp(next_modular):.10f}"
        )

        print(f"Z7: {normalizer:.12e}")

        print(
            f"NEXT P: {math.exp(log_probability):.14e}"
        )

    data_signature = hashlib.sha256(
        encoded.tobytes()
    ).hexdigest()

    memory_signature = hashlib.sha256(
        final_model.first.tobytes()
        + final_model.second.tobytes()
    ).hexdigest()

    return (
        path,
        combination,
        next_local,
        next_modular,
        data_signature,
        memory_signature
    )


# =====================================================================
# PROVERA ISTIH NEXT KOMBINACIJA
# =====================================================================

def verify_duplicates(results):

    for first, second in itertools.combinations(results, 2):

        if first[1] != second[1]:
            continue

        print()

        print("PROVERA ISTOG NEXT REZULTATA")

        print(first[0].name)

        print(second[0].name)

        if first[4] == second[4]:

            print("Identicni ulazni podaci.")

            continue

        if first[5] == second[5]:

            print(
                "Upozorenje: razlicita istorija daje identicnu memoriju."
            )

            continue

        if (
            np.allclose(
                first[2],
                second[2],
                atol=1.0e-12,
                rtol=1.0e-10
            )
            and
            np.allclose(
                first[3],
                second[3],
                atol=1.0e-12,
                rtol=1.0e-10
            )
        ):

            print(
                "Upozorenje: skoro identicne kvantne raspodele."
            )

            continue

        if (
            np.ptp(first[2]) < 1.0e-12
            or np.ptp(second[2]) < 1.0e-12
        ):

            print(
                "Upozorenje: skoro konstantna lokalna raspodela."
            )

            continue

        require(
            exact_modular_map(
                first[2],
                first[3]
            )[1] == first[1],
            "Prvi MAP nije ponovljiv."
        )

        require(
            exact_modular_map(
                second[2],
                second[3]
            )[1] == second[1],
            "Drugi MAP nije ponovljiv."
        )

        print(
            "Razlicite kvantne resetke daju isti MAP maksimum."
        )


# =====================================================================
# MAIN
# =====================================================================

def main():

    print(LINE)

    print("Quantum Structured Lattices V2")

    print("Dual Quantum Memory | Cyclic Hamiltonian")

    print("Qiskit 2 x 6 Qubits | Coherent Phase Evolution")

    print("Exact Modular Distribution | Exact Global MAP")

    print(LINE, flush=True)

    files = resolve_files()

    if RUN_INTERNAL_CHECKS:

        internal_checks()

    results = []

    for path in files:

        results.append(
            process_dataset(path)
        )

    verify_duplicates(results)

    print()

    print(LINE)


if __name__ == "__main__":

    main()



"""
==================================================================
Quantum Structured Lattices V2
Dual Quantum Memory | Cyclic Hamiltonian
Qiskit 2 x 6 Qubits | Coherent Phase Evolution
Exact Modular Distribution | Exact Global MAP
==================================================================

loto7_4740_k101.csv
VALIDACIJA | NLL 16.54734787
TEST       | NLL 16.54790403
NEXT       | 02 13 15 18 25 36 38

loto7_4740_k101_loto_2992.csv
VALIDACIJA | NLL 16.54723823
TEST       | NLL 16.54971297
NEXT       | 02 04 06 11 14 23 33

loto7_4740_k101_loto_plus_1748.csv
VALIDACIJA | NLL 16.54799456
TEST       | NLL 16.54970136
NEXT       | 03 16 18 23 27 28 30

==================================================================
"""



"""
Structured Lattices.

Koristim matematičku ideju strukturiranih rešetki i modularnih polinomskih operacija iz oblasti na kojoj se zasnivaju NIST standardi FIPS 203 i FIPS 204.

Za NEXT svaku sedmorku predstavljam polinomom sa 39 koeficijenata.

Komponenta	                        V1 Hybrid	                V2 Quantum
Istorijsko učenje	                Klasični uslovni momenti	Kvantna memorija
Modularna geometrija	            Da	                        Da
Polinomske transformacije	        Hibridne	                Kvantne
Qiskit amplitudna interferencija	Da	                        Da
Klasični ML	                        Da	                        Ne

Ovo je prediktivna adaptacija matematičke strukture rešetki. 
Programi neće predstavljati NIST kriptografske implementacije.


Koristim ciklične pomake 39 koeficijenata, uz različite načine učenja i izbora sedmorke.


V1 uči koji su pomaci prethodne sedmorke bili korisni za sledeće kolo. 
V2 ima dva kvantna registra. Jedan prati brojeve, a drugi ostatak zbira sedmorke pri deljenju sa 39. Nijedan ostatak neće biti zabranjen.


V2 Quantum koristi dve kvantne memorije na cikličnoj rešetki sa 39 pozicija.

Prva memorija opisuje evoluciju pojedinačnih brojeva. Druga opisuje modularni položaj kompletne sedmorke.
- Qiskit HamiltonianGate.
- Dva šestokubitna registra.
- Koherentna evolucija i fazni upis istorije.
- Modularna konvolucija.
- Zajednička raspodela sedmorke.
- Egzaktna normalizacija preko modularnog dinamičkog programiranja.
Nema klasičnih ML prediktora.


V1 koristi interferenciju naučenih cikličnih pomaka. 
V2 koristi unitarnu evoluciju dve kvantne memorije bez klasičnog ML prediktora.

Ovo su adaptacije modularne geometrije za Loto 7/39, bez implementacije kriptografskih algoritama. 
Matematičku konstrukciju sam pregledao. 
"""
