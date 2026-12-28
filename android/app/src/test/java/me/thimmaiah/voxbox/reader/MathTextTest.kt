package me.thimmaiah.voxbox.reader

import org.junit.Assert.assertEquals
import org.junit.Test

class MathTextTest {
    private val bs = "\\"

    @Test
    fun algebraFromTheFieldTestBecomesReadable() {
        assertEquals("a × a = a²", latexToReadable("a ${bs}times a = a^2"))
        assertEquals("a ÷ a = 1", latexToReadable("a ${bs}div a = 1"))
        assertEquals("a ≠ 0", latexToReadable("a ${bs}neq 0"))
        assertEquals("X¹ × X¹ × X¹ = X^(1+1+1) = X³", latexToReadable("X^1 ${bs}times X^1 ${bs}times X^1 = X^{1+1+1} = X^3"))
        assertEquals("X⁄5 − 2", latexToReadable("${bs}frac{X}{5} − 2"))
    }

    @Test
    fun matricesAndCasesReadAsGridsNotCommandNames() {
        val row = "$bs$bs"
        assertEquals("A = [2, -1 ; -1, 2]", latexToReadable("A = ${bs}begin{bmatrix} 2 & -1 $row -1 & 2 ${bs}end{bmatrix}"))
        assertEquals("b = (0 ; 3)", latexToReadable("b = ${bs}begin{pmatrix}0 $row 3${bs}end{pmatrix}"))
        assertEquals("{ 2x − y = 0 ; x = 1 }", latexToReadable("${bs}begin{cases} 2x − y = 0 $row x = 1 ${bs}end{cases}"))
        assertEquals("{a}", latexToReadable("${bs}{a${bs}}"))
    }

    @Test
    fun fractionsRootsGreekAndIndices() {
        assertEquals("(a+b)⁄2", latexToReadable("${bs}frac{a+b}{2}"))
        assertEquals("√x + ∛8", latexToReadable("${bs}sqrt{x} + ${bs}sqrt[3]{8}"))
        assertEquals("v₀ + at", latexToReadable("v_0 + at"))
        assertEquals("F = mv² ⁄ r", latexToReadable("F = mv^2 ${bs}text{ ⁄ } r"))
        assertEquals("θ ≤ 90°", latexToReadable("${bs}theta ${bs}leq 90^${bs}circ"))
        assertEquals("E = mc²", latexToReadable("E = mc^{2}"))
        assertEquals("x^Q", latexToReadable("x^Q"))
    }
}
