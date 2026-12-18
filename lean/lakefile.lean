import Lake
open Lake DSL

package «SenthamilMarabu» where

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.15.0"

@[default_target]
lean_lib «SenthamilMarabu» where
  roots := #[
    `SenthamilMarabu.Maiyam,
    `SenthamilMarabu.MuzhuNool,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu01,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu02,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu03,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu04,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu05,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu06,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu07,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu08,
    `SenthamilMarabu.NoolCorpus.EzhuthuOthu09,
    `SenthamilMarabu.NoolCorpus.SolOthu01,
    `SenthamilMarabu.NoolCorpus.SolOthu02,
    `SenthamilMarabu.NoolCorpus.SolOthu03,
    `SenthamilMarabu.NoolCorpus.SolOthu04,
    `SenthamilMarabu.NoolCorpus.SolOthu05,
    `SenthamilMarabu.NoolCorpus.SolOthu06,
    `SenthamilMarabu.NoolCorpus.SolOthu07,
    `SenthamilMarabu.NoolCorpus.SolOthu08,
    `SenthamilMarabu.NoolCorpus.SolOthu09,
    `SenthamilMarabu.NoolCorpus.PorulOthu01,
    `SenthamilMarabu.NoolCorpus.PorulOthu02,
    `SenthamilMarabu.NoolCorpus.PorulOthu03,
    `SenthamilMarabu.NoolCorpus.PorulOthu04,
    `SenthamilMarabu.NoolCorpus.PorulOthu05,
    `SenthamilMarabu.NoolCorpus.PorulOthu06,
    `SenthamilMarabu.NoolCorpus.PorulOthu07,
    `SenthamilMarabu.NoolCorpus.PorulOthu08,
    `SenthamilMarabu.NoolCorpus.PorulOthu09
  ]

lean_lib «SenthamilMarabuKanitham» where
  roots := #[`SenthamilMarabu.Kanitham]
