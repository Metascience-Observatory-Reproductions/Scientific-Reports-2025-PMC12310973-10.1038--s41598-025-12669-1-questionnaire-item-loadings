% Regenerate the "Loading" column of Table 8 of PMC12310973 (Sci Rep 15, 27813, 2025).
% MATLAB's rng(42) Mersenne Twister stream is the same as NumPy's np.random.seed(42), so the
% recipe in MATLAB is   rng(42); loading = round(8.5 + 0.8 * rand(38, 1), 2);
% GNU Octave seeds its Mersenne Twister differently, so under Octave the script loads MATLAB's
% rng(42) state from mt19937_seed42_state.txt (624 state words, then the position 1).
% Run:  octave --no-gui --quiet replay.m     (or run replay in MATLAB)

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed42_state.txt'));
else
  rng(42);
end
loading = round((8.5 + 0.8 * rand(38, 1)) * 100) / 100;   % rows 1-38 of Table 8, in order

pub = [8.8 9.26 9.09 8.98 8.62 8.62 8.55 9.19 8.98 9.07 8.52 9.28 9.17 8.67 8.65 8.65 8.74 8.92 8.85 ...
       8.73 8.99 8.61 8.73 8.79 8.86 9.13 8.66 8.91 8.97 8.54 8.99 8.64 8.55 9.26 9.27 9.15 8.74 8.58]';
ok = abs(pub - loading) < 1e-9;
for i = find(~ok)'
  fprintf('row %d: published %.2f, generated %.2f\n', i, pub(i), loading(i));
end
fprintf('%d of %d Table 8 loadings reproduced in MATLAB/Octave.\n', nnz(ok), numel(ok));
if nnz(ok) ~= numel(ok)
  exit(1);
end
