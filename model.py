import math
from pathlib import Path
from typing import Dict, List, Tuple


k = 3
M = 2 ** k


CODEBOOK: Dict[str, complex] = {
    "000": 1 + 1j, "001": 3 + 1j, "010": 5 + 1j, "011": 7 + 1j,
    "100": 1 + 3j, "101": 3 + 3j, "110": 5 + 3j, "111": 7 + 3j,
}


A = 2 + 1j
B = 1 - 1j
C = 0.15 + 0.05j
D = 1.5 + 0.2j


MOBIUS_DETERMINANT = A * D - B * C


RECOVERY_TOLERANCE = 1e-10
STATE_MATCH_TOLERANCE = 1e-6
ANGLE_TOLERANCE_DEG = 1e-5
POLE_TOLERANCE = 1e-12
MIN_POLE_DISTANCE = 0.5
FD_STEP = 1e-7



def is_finite_complex(value: complex) -> bool:
    try:
        value = complex(value)
    except (TypeError, ValueError, OverflowError):
        return False
    return math.isfinite(value.real) and math.isfinite(value.imag)



def validate_mobius_parameters(a, b, c, d) -> None:
    if not all(is_finite_complex(x) for x in (a, b, c, d)):
        raise ValueError("Mobius parameters must be finite.")
    determinant = a * d - b * c
    if not is_finite_complex(determinant) or abs(determinant) <= POLE_TOLERANCE:
        raise ValueError("Singular Mobius transformation.")
    if abs(c) > POLE_TOLERANCE:
        pole = -d / c
        for point in CODEBOOK.values():
            if abs(point - pole) < MIN_POLE_DISTANCE:
                raise ValueError("Codebook state too close to Mobius pole.")



def validate_model_parameters() -> None:
    if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
        raise ValueError("Invalid bit group size.")
    if M != 2 ** k:
        raise ValueError("Invalid codebook size.")
    if len(CODEBOOK) != M:
        raise ValueError("Incorrect number of codebook states.")
    expected_labels = {format(i, f"0{k}b") for i in range(M)}
    if set(CODEBOOK.keys()) != expected_labels:
        raise ValueError("Invalid codebook labels.")
    if len(set(CODEBOOK.values())) != M:
        raise ValueError("Codebook points must be unique.")
    if not all(is_finite_complex(p) for p in CODEBOOK.values()):
        raise ValueError("Codebook points must be finite.")
    validate_mobius_parameters(A, B, C, D)



def bytes_to_bits(data: bytes) -> str:
    if not isinstance(data, bytes):
        raise TypeError("Data must be bytes.")
    return "".join(f"{byte:08b}" for byte in data)



def bits_to_bytes(bits: str) -> bytes:
    if not isinstance(bits, str):
        raise TypeError("Bits must be a string.")
    if len(bits) % 8 != 0:
        raise ValueError("Bit length must be divisible by 8.")
    if any(bit not in "01" for bit in bits):
        raise ValueError("Invalid binary data.")
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))



def pad_bits(bits: str) -> Tuple[str, int]:
    if not isinstance(bits, str):
        raise TypeError("Bits must be a string.")
    if any(bit not in "01" for bit in bits):
        raise ValueError("Invalid binary data.")
    padding = (k - len(bits) % k) % k
    return bits + "0" * padding, padding



def bits_to_states(bits: str) -> List[complex]:
    padded_bits, _ = pad_bits(bits)
    return [CODEBOOK[padded_bits[i:i + k]] for i in range(0, len(padded_bits), k)]



def states_to_bits(points: List[complex]) -> str:
    if not isinstance(points, list):
        raise TypeError("Points must be a list.")
    inverse_codebook = {point: label for label, point in CODEBOOK.items()}
    recovered = []
    for point in points:
        try:
            point = complex(point)
        except (TypeError, ValueError, OverflowError):
            raise ValueError("Invalid geometric point.")
        if not is_finite_complex(point):
            raise ValueError("Non-finite geometric point.")
        nearest = min(inverse_codebook, key=lambda s: abs(point - s))
        if abs(point - nearest) > STATE_MATCH_TOLERANCE:
            raise ValueError("Recovery failed. Please resend the data.")
        recovered.append(inverse_codebook[nearest])
    return "".join(recovered)



def mobius(z: complex, a=A, b=B, c=C, d=D) -> complex:
    denominator = c * z + d
    if abs(denominator) <= POLE_TOLERANCE:
        raise ZeroDivisionError("Point too close to Mobius pole.")
    return (a * z + b) / denominator



def mobius_inverse(w: complex, a=A, b=B, c=C, d=D) -> complex:
    denominator = a - c * w
    if abs(denominator) <= POLE_TOLERANCE:
        raise ZeroDivisionError("Inverse denominator too small.")
    return (d * w - b) / denominator



def mobius_derivative(z: complex, a=A, b=B, c=C, d=D) -> complex:
    denominator = c * z + d
    determinant = a * d - b * c
    if abs(denominator) <= POLE_TOLERANCE:
        raise ZeroDivisionError("Derivative undefined at pole.")
    if abs(determinant) <= POLE_TOLERANCE:
        raise ValueError("Singular transformation.")
    return determinant / denominator ** 2



def finite_difference_tangent(z0: complex, u: complex, h: float = FD_STEP) -> complex:
    """Tangent of f(z0 + t*u) at t = 0 by the forward difference."""
    return (mobius(z0 + h * u) - mobius(z0)) / h



def geometric_encode(data: bytes) -> Tuple[List[complex], int]:
    if not isinstance(data, bytes):
        raise TypeError("Data must be bytes.")
    validate_model_parameters()
    bits = bytes_to_bits(data)
    states = bits_to_states(bits)
    return [mobius(s) for s in states], len(bits)



def geometric_decode(hidden_points: List[complex], original_bit_length: int) -> bytes:
    if (not isinstance(original_bit_length, int) or isinstance(original_bit_length, bool)
            or original_bit_length < 0 or original_bit_length % 8 != 0):
        raise ValueError("Invalid original bit length.")
    if not isinstance(hidden_points, list):
        raise TypeError("Hidden points must be a list.")
    validate_model_parameters()
    required_points = math.ceil(original_bit_length / k)
    if len(hidden_points) != required_points:
        raise ValueError("Recovery failed. Please resend the data.")
    recovered_states = [mobius_inverse(p) for p in hidden_points]
    recovered_bits = states_to_bits(recovered_states)
    if len(recovered_bits) < original_bit_length:
        raise ValueError("Recovery failed. Please resend the data.")
    if any(bit != "0" for bit in recovered_bits[original_bit_length:]):
        raise ValueError("Recovery failed. Please resend the data.")
    return bits_to_bytes(recovered_bits[:original_bit_length])



def add_noise(points: List[complex], noise_level: float) -> List[complex]:
    if not isinstance(points, list):
        raise TypeError("Points must be a list.")
    if not isinstance(noise_level, (int, float)):
        raise TypeError("Noise level must be numeric.")
    return [p + noise_level for p in points]



def angle_between(v1: complex, v2: complex) -> float:
    denominator = abs(v1) * abs(v2)
    if denominator <= POLE_TOLERANCE:
        raise ValueError("Zero vector cannot define an angle.")
    cosine = (v1.real * v2.real + v1.imag * v2.imag) / denominator
    cosine = max(-1.0, min(1.0, cosine))
    return math.degrees(math.acos(cosine))



def maximum_inverse_error() -> float:
    points = list(CODEBOOK.values()) + [2 + 4j]
    return max((abs(mobius_inverse(mobius(p)) - p) for p in points), default=0.0)



def maximum_angle_error() -> float:
    angles_deg = [30, 45, 60, 90, 120]
    errors = []
    for point in CODEBOOK.values():
        for angle in angles_deg:
            theta = math.radians(angle)
            u1 = 1 + 0j
            u2 = complex(math.cos(theta), math.sin(theta))
            original = angle_between(u1, u2)
            t1 = finite_difference_tangent(point, u1)
            t2 = finite_difference_tangent(point, u2)
            transformed = angle_between(t1, t2)
            errors.append(abs(original - transformed))
    return max(errors, default=0.0)



def maximum_tangent_error() -> float:
    errors = []
    for point in CODEBOOK.values():
        derivative = mobius_derivative(point)
        for angle in [0, 30, 45, 60, 90, 120]:
            theta = math.radians(angle)
            u = complex(math.cos(theta), math.sin(theta))
            errors.append(abs(finite_difference_tangent(point, u) - derivative * u))
    return max(errors, default=0.0)



def minimum_hidden_separation() -> float:
    hp = [mobius(p) for p in CODEBOOK.values()]
    return min((abs(hp[i] - hp[j]) for i in range(len(hp)) for j in range(i + 1, len(hp))), default=0.0)



def test_mobius_inverse_recovery() -> bool:
    return maximum_inverse_error() <= RECOVERY_TOLERANCE



EXAMPLES = ["A", "Hello", "Mobius", "Mobius geometric data hiding", "أ", "الرياضيات",
    "مرحبا", "تحويل موبيوس", "إخفاء البيانات باستخدام تحويل موبيوس",
    "هذا مثال أطول لاختبار استرجاع البيانات باستخدام النموذج الرياضي المقترح.",
    "123456789", "ABC123", "2026", "MATH", "math", "رياضيات1122", "مرحبا!",
    "Test@2026", "#Data$2026", "A1B2C3"]



def test_geometric_data_recovery() -> bool:
    for text in EXAMPLES:
        data = text.encode("utf-8")
        points, bit_length = geometric_encode(data)
        if geometric_decode(points, bit_length) != data:
            return False
    return True



def test_coding_capacity() -> bool:
    return M == 2 ** k and math.isclose(math.log2(M), k) and len(CODEBOOK) == M



def test_conformality() -> bool:
    return maximum_angle_error() <= ANGLE_TOLERANCE_DEG



def test_incomplete_recovery_rejection() -> bool:
    points, bit_length = geometric_encode(b"TEST DATA")
    try:
        geometric_decode(points[:-1], bit_length)
    except ValueError:
        return True
    return False



def test_invalid_bit_length_rejection() -> bool:
    try:
        geometric_decode([], 7)
    except ValueError:
        return True
    return False



def test_padding_validation() -> bool:
    data = b"A"
    points, bit_length = geometric_encode(data)
    padded_bits, padding = pad_bits(bytes_to_bits(data))
    if padding == 0:
        return False
    changed = padded_bits[-k:][:-1] + "1"
    attacked = list(points)
    attacked[-1] = mobius(CODEBOOK[changed])
    try:
        geometric_decode(attacked, bit_length)
    except ValueError:
        return True
    return False



def run_noise_tests() -> List[Dict[str, object]]:
    data = b"K"
    points, bit_length = geometric_encode(data)
    original_states = bits_to_states(bytes_to_bits(data))
    results = []
    for noise in [0.0, 1e-8, 1e-7, 1e-6, 1e-5]:
        noisy = add_noise(points, noise)
        try:
            recovered = geometric_decode(noisy, bit_length)
            success = recovered == data
            rs = [mobius_inverse(p) for p in noisy]
            errors = [abs(rs[i] - original_states[i]) for i in range(len(original_states))]
            max_error = max(errors, default=0.0)
            mean_error = sum(errors) / len(errors) if errors else 0.0
            recovered_text = recovered.decode("utf-8")
        except ValueError:
            success, max_error, mean_error, recovered_text = False, None, None, ""
        results.append({"text": "K", "bytes": len(data), "bit_length": bit_length,
            "points": len(points), "padding": len(points) * k - bit_length, "noise": noise,
            "recovered_text": recovered_text, "success": success,
            "max_error": max_error, "mean_error": mean_error})
    return results



def run_examples() -> List[Dict[str, object]]:
    results = []
    for text in EXAMPLES:
        data = text.encode("utf-8")
        points, bit_length = geometric_encode(data)
        recovered = geometric_decode(points, bit_length)
        original_states = bits_to_states(bytes_to_bits(data))
        rs = [mobius_inverse(p) for p in points]
        errors = [abs(rs[i] - original_states[i]) for i in range(len(original_states))]
        results.append({"text": text, "bytes": len(data), "bit_length": bit_length,
            "points": len(points), "padding": len(points) * k - bit_length, "noise": 0.0,
            "recovered_text": recovered.decode("utf-8"), "success": recovered == data,
            "max_error": max(errors, default=0.0),
            "mean_error": sum(errors) / len(errors) if errors else 0.0})
    results.extend(run_noise_tests())
    return results

def display_text(text: str) -> str:
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except ImportError:
        return text

def print_examples(results) -> None:
    print()
    print("GEOMETRIC DATA RECOVERY EXPERIMENTS")
    print("-" * 150)
    print(f"{'Text':<60}{'Bytes':>7}{'Bits':>8}{'Points':>9}{'Padding':>10}"
          f"{'Noise':>12}{'Recovery':>11}{'Max error':>13}")
    print("-" * 125)
    for r in results:
        text = str(r["text"])
        if len(text) > 70:
            text = text[:66] + "..."
        text = display_text(text)
        me = f"{r['max_error']:.6e}" if isinstance(r["max_error"], (int, float)) else "-"
        print(f"{text:<60}{r['bytes']:>7}{r['bit_length']:>8}{r['points']:>9}{r['padding']:>10}"
              f"{r['noise']:>12.1e}{'PASS' if r['success'] else 'FAIL':>11}{me:>13}")
    print("-" * 150)
    ok = sum(1 for r in results if r["success"])
    total = len(results)
    print(f"Total experiments      : {total}")
    print(f"Successful recoveries  : {ok}")
    print(f"Failed recoveries      : {total - ok}")
    print(f"Recovery success rate  : {ok / total * 100 if total else 0.0:.2f}%")

def conformality_table() -> List[Dict[str, object]]:
    """Runs the conformality test over the whole codebook and every angle."""
    rows = []
    for label, point in CODEBOOK.items():
        for angle in [30, 45, 60, 90, 120]:
            theta = math.radians(angle)
            u1 = 1 + 0j
            u2 = complex(math.cos(theta), math.sin(theta))
            t1 = finite_difference_tangent(point, u1)
            t2 = finite_difference_tangent(point, u2)
            after = angle_between(t1, t2)
            error = abs(angle - after)
            rows.append({
                "state": label,
                "z": f"{point.real:.0f}{point.imag:+.0f}i",
                "angle": angle,
                "angle_after": after,
                "error_deg": error,
                "pass": error <= ANGLE_TOLERANCE_DEG,
            })
    return rows



def print_conformality_table(rows) -> None:
    print()
    print("LOCAL CONFORMALITY TEST - WHOLE CODEBOOK")
    print("-" * 78)
    print(f"{'State':<8}{'z':<12}{'Angle':>8}{'After':>16}{'Error (deg)':>16}{'Result':>10}")
    print("-" * 78)
    for r in rows:
        print(f"{r['state']:<8}{r['z']:<12}{r['angle']:>8.0f}"
              f"{r['angle_after']:>16.9f}{r['error_deg']:>16.3e}"
              f"{'PASS' if r['pass'] else 'FAIL':>10}")
    print("-" * 78)
    worst = max(rows, key=lambda x: x["error_deg"])
    ok = sum(1 for r in rows if r["pass"])
    print(f"Cases: {len(rows)} | Passed: {ok} | Worst: state {worst['state']}, "
          f"{worst['angle']:.0f} deg, {worst['error_deg']:.3e} deg")
def print_conformality_table(rows) -> None:
    print()
    print("LOCAL CONFORMALITY TEST - WHOLE CODEBOOK")
    print("-" * 78)
    print(f"{'State':<8}{'z':<12}{'Angle':>8}{'After':>16}{'Error (deg)':>16}{'Result':>10}")
    print("-" * 78)
    for r in rows:
        print(f"{r['state']:<8}{r['z']:<12}{r['angle']:>8.0f}"
              f"{r['angle_after']:>16.9f}{r['error_deg']:>16.3e}"
              f"{'PASS' if r['pass'] else 'FAIL':>10}")
    print("-" * 78)
    worst = max(rows, key=lambda x: x["error_deg"])
    ok = sum(1 for r in rows if r["pass"])
    print(f"Cases: {len(rows)} | Passed: {ok} | Worst: state {worst['state']}, "
          f"{worst['angle']:.0f} deg, {worst['error_deg']:.3e} deg")



def print_rejection_tests() -> None:
    print()
    print("REJECTION TESTS - SECTION 6.2.3")
    print("-" * 90)

    data = b"A"
    points, bit_length = geometric_encode(data)
    required = math.ceil(bit_length / k)
    print("1) Incomplete number of points")
    print(f"   Data = {data!r}, L = {bit_length} bits, required N = {required} points")
    print(f"   Given N = {required - 1} points (last point removed)")
    try:
        geometric_decode(points[:-1], bit_length)
        print("   Result: ACCEPTED (unexpected)")
    except ValueError as error:
        print(f"   Result: REJECTED -> {type(error).__name__}: {error}")
    print("-" * 90)

    print("2) Invalid original bit length")
    print(f"   Data = {data!r}, correct L = {bit_length} bits, N = {len(points)} points")
    print("   Given L = 7 (not a multiple of 8)")
    try:
        geometric_decode(points, 7)
        print("   Result: ACCEPTED (unexpected)")
    except ValueError as error:
        print(f"   Result: REJECTED -> {type(error).__name__}: {error}")
    print("-" * 90)

    padded_bits, padding = pad_bits(bytes_to_bits(data))
    changed = padded_bits[-k:][:-1] + "1"
    attacked = list(points)
    attacked[-1] = mobius(CODEBOOK[changed])
    print("3) Incorrect padding bits")
    print(f"   Data = {data!r}, L = {bit_length} bits, padding = {padding} zero bit(s)")
    print(f"   Original padded bits = {padded_bits}")
    print(f"   Changed last group {padded_bits[-k:]} -> {changed}")
    try:
        geometric_decode(attacked, bit_length)
        print("   Result: ACCEPTED (unexpected)")
    except ValueError as error:
        print(f"   Result: REJECTED -> {type(error).__name__}: {error}")
    print("-" * 90)



def run_tests() -> None:
    validate_model_parameters()
    tests = [
        ("Mobius inverse recovery", test_mobius_inverse_recovery),
        ("Geometric data recovery", test_geometric_data_recovery),
        ("Coding capacity", test_coding_capacity),
        ("Local conformality / angle", test_conformality),
        ("Incomplete recovery rejection", test_incomplete_recovery_rejection),
        ("Invalid bit length rejection", test_invalid_bit_length_rejection),
        ("Padding validation", test_padding_validation),
    ]
    print()
    print("MOBIUS GEOMETRIC DATA HIDING - WITHOUT ENCRYPTION")
    print("-" * 65)
    print(f"k = {k}")
    print(f"M = {M}")
    print(f"Capacity = {math.log2(M):.0f} bits/state")
    print(f"|ad-bc| = {abs(MOBIUS_DETERMINANT):.12f}")
    print(f"Minimum hidden-codebook separation = {minimum_hidden_separation():.6e}")
    print(f"Maximum inverse error = {maximum_inverse_error():.6e}")
    print(f"Finite-difference step h = {FD_STEP:.0e}")
    print(f"Maximum tangent error = {maximum_tangent_error():.6e}")
    print(f"Maximum angle error = {maximum_angle_error():.6e} degrees")
    print("-" * 65)
    passed = 0
    for name, fn in tests:
        try:
            result = bool(fn())
        except Exception as error:
            result = False
            print(f"{name:<40} FAIL ({type(error).__name__}: {error})")
        else:
            print(f"{name:<40} {'PASS' if result else 'FAIL'}")
        if result:
            passed += 1
    print("-" * 65)
    print(f"Tests passed: {passed}/{len(tests)}")
    print(f"OVERALL RESULT: {'PASS' if passed == len(tests) else 'FAIL'}")
    print("-" * 65)
    conf_rows = conformality_table()
    print_conformality_table(conf_rows)


    results = run_examples()
    print_examples(results)
    print()
    print()



if __name__ == "__main__":
    
    run_tests()
    print_rejection_tests()
