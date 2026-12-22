% Regenerate ESI Tables 2-5 of Khan et al. 2018 (RSC Adv. 8, 25423) in MATLAB or GNU Octave
% and compare every cell with esi_tables_2_5.csv.
% MATLAB: rng('default') is the Mersenne Twister seeded with 5489. Octave reaches the same
% stream only after loading the state in mt19937_seed5489_state.txt.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end

fid = fopen('tables_2_3.csv');
b = textscan(fid, ['%s %s %s' repmat(' %f', 1, 11)], 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
base = [b{4:14}];
T2 = base(1:10, :);                 % Table 2, SPEES/PVDF/Pt (first trial)
T3 = base(11:20, :);                % Table 3, SPEES/PVDF/SGO/Pt (first trial)

fid = fopen('esi_tables_2_5.csv');
p = textscan(fid, repmat('%s ', 1, 14), 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
txt = [p{4:14}];                    % printed cells as text, ESI Tables 2, 3, 4, 5
pub = str2double(txt);
nd = cellfun(@(s) numel(s) - find(s == '.', 1), txt);   % printed decimals

gen = zeros(40, 11);
for run = 1:80
  c_low = 0;  while c_low < 0.7,  c_low = 0.8 * rand;  end
  c_mid = 0;  while c_mid < 4.0,  c_mid = 4.1 * rand;  end
  c_high = 0; while c_high < 0.1, c_high = 0.2 * rand; end
  C = [c_low c_low c_mid c_mid c_mid c_mid c_mid c_mid c_mid c_high c_high];
  U = rand(10, 11);                 % filled column by column
  if run == 5,  gen(21:30, :) = T3 + U .* C; end   % ESI Table 4
  if run == 6,  gen(31:40, :) = T3 + U .* C; end   % ESI Table 5
  if run == 79, gen(1:10, :)  = T2 + U .* C; end   % ESI Table 2
  if run == 80, gen(11:20, :) = T2 + U .* C; end   % ESI Table 3
end

v4 = round(gen * 1e4);              % the 4-decimal value, in units of 1e-4
step = 10 .^ (4 - nd);              % printed step, in units of 1e-4
pub4 = round(pub * 1e4);
truncated = floor(v4 ./ step) .* step == pub4;
rounded = floor(v4 ./ step + 0.5) .* step == pub4;
ok = (truncated | rounded) & abs(pub - gen) < 10 .^ -nd;
for t = 1:4
  fprintf('ESI Table %d: %d of 110 cells reproduced\n', t + 1, nnz(ok(10*t-9:10*t, :)));
end
fprintf('truncated and rounded alike: %d; truncated only: %d; rounded only: %d\n', ...
        nnz(truncated & rounded), nnz(truncated & ~rounded), nnz(rounded & ~truncated));
fprintf('%d of %d published cells reproduced in MATLAB/Octave.\n', nnz(ok), numel(ok));
if nnz(ok) ~= numel(ok)
  exit(1);
end
