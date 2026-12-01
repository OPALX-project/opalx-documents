file(RELATIVE_PATH _relPath "${PROJECT_SOURCE_DIR}" "${CMAKE_CURRENT_SOURCE_DIR}")
message(STATUS "Adding unit tests found in ${_relPath}")

add_opalx_test(TestDecayChain USE_GTEST_MAIN)

# Native COF/MATCH checks each do substantial ray work in Debug. Keep their
# independent lifecycles in bounded targets, using the standard helper/launcher
# and its unchanged 300-second timeout. Every GTest case runs exactly once.
add_opalx_test(TestMatchCmd USE_GTEST_MAIN LABELS tps
               ARGS --gtest_filter=-MatchCommandTest.CoastingKv*)
add_opalx_test(TestMatchCmdMPI SOURCES TestMatchCmd.cpp NUM_PROCS 2 USE_GTEST_MAIN LABELS tps
               ARGS --gtest_filter=-MatchCommandTest.CoastingKv*)
foreach(_case PreservesRetainedCofSnapshot FailedRerunsInvalidateResults)
  add_opalx_test(TestMatchCmdKv_${_case} SOURCES TestMatchCmd.cpp USE_GTEST_MAIN LABELS tps
                 ARGS --gtest_filter=MatchCommandTest.CoastingKv${_case})
  add_opalx_test(TestMatchCmdKv_${_case}MPI SOURCES TestMatchCmd.cpp NUM_PROCS 2
                 USE_GTEST_MAIN LABELS tps
                 ARGS --gtest_filter=MatchCommandTest.CoastingKv${_case})
endforeach()
