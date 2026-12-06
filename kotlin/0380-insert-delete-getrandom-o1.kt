// 380. Insert Delete GetRandom O(1)
// https://leetcode.com/problems/insert-delete-getrandom-o1/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep values in a list for O(1) random choice and a dict from value to
//   its index. To remove, move the last value into the removed slot,
//   update its index, then pop the end of the list.
//
// Complexity: time O(1) average per operation, space O(n)

class RandomizedSet() {

    private val vals = ArrayList<Int>()
    private val pos = HashMap<Int, Int>()

    fun insert(`val`: Int): Boolean {
        if (pos.containsKey(`val`)) return false
        pos[`val`] = vals.size
        vals.add(`val`)
        return true
    }

    fun remove(`val`: Int): Boolean {
        val idx = pos[`val`] ?: return false
        val last = vals[vals.size - 1]
        vals[idx] = last
        pos[last] = idx
        vals.removeAt(vals.size - 1)
        pos.remove(`val`)
        return true
    }

    fun getRandom(): Int {
        return vals[kotlin.random.Random.nextInt(vals.size)]
    }
}
