
<script setup>
import { ref, watch } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';

const API_URL = 'http://localhost:3000';

const route = useRoute();
const router = useRouter();

const tutor = ref(null);
const pets = ref([]);

const nomePet = ref('');
const especiePet = ref('');

const carregando = ref(false);
const salvandoPet = ref(false);
const excluindoTutor = ref(false);

const erro = ref('');
const sucesso = ref('');

function obterTutorId() {
  const id = String(route.params.id ?? '').trim();

  if (!id) {
    throw new Error('ID do tutor não informado.');
  }

  return id;
}

function normalizarId(id) {
  return String(id ?? '').trim();
}

async function lerResposta(resposta) {
  const texto = await resposta.text();

  if (!texto) {
    return null;
  }

  try {
    return JSON.parse(texto);
  } catch {
    return texto;
  }
}

function mensagemErro(resultado, mensagemPadrao) {
  if (typeof resultado === 'string' && resultado.trim()) {
    return resultado;
  }

  return (
    resultado?.message ||
    resultado?.erro ||
    resultado?.error ||
    mensagemPadrao
  );
}

async function carregarTutor() {
  carregando.value = true;
  erro.value = '';
  tutor.value = null;
  pets.value = [];

  try {
    const tutorId = obterTutorId();

    const [resTutor, resPets] = await Promise.all([
      fetch(
        `${API_URL}/tutores/${encodeURIComponent(tutorId)}`
      ),
      fetch(
        `${API_URL}/pets?tutorId=${encodeURIComponent(tutorId)}`
      ),
    ]);

    const [dadosTutor, dadosPets] = await Promise.all([
      lerResposta(resTutor),
      lerResposta(resPets),
    ]);

    if (!resTutor.ok) {
      throw new Error(
        mensagemErro(dadosTutor, 'Não foi possível carregar o tutor.')
      );
    }

    if (!resPets.ok) {
      throw new Error(
        mensagemErro(dadosPets, 'Não foi possível carregar os pets.')
      );
    }

    tutor.value = dadosTutor;

    // Aceita uma lista direta ou uma resposta no formato { pets: [] }.
    const listaPets = Array.isArray(dadosPets)
      ? dadosPets
      : Array.isArray(dadosPets?.pets)
        ? dadosPets.pets
        : null;

    if (!listaPets) {
      throw new Error(
        'A API de pets não retornou uma lista válida.'
      );
    }

    // Compatível com tutorId, tutor_id e idTutor.
    // O backend ainda precisa persistir o vínculo corretamente.
    pets.value = listaPets.filter((pet) => {
      const idVinculado =
        pet.tutorId ??
        pet.tutor_id ??
        pet.idTutor;

      return normalizarId(idVinculado) === normalizarId(tutorId);
    });
  } catch (e) {
    console.error('Erro ao carregar tutor e pets:', e);
    erro.value = e.message || 'Erro ao carregar os dados.';
  } finally {
    carregando.value = false;
  }
}

async function cadastrarPet() {
  erro.value = '';
  sucesso.value = '';

  const nome = nomePet.value.trim();
  const especie = especiePet.value;

  if (!nome || !especie) {
    erro.value = 'Preencha o nome e a espécie do pet.';
    return;
  }

  salvandoPet.value = true;

  try {
    const tutorId = obterTutorId();

    const dadosPet = {
      nome,
      especie,
      tutorId: /^\d+$/.test(tutorId)
        ? Number(tutorId)
        : tutorId,
    };

    const resposta = await fetch(`${API_URL}/pets`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(dadosPet),
    });

    const resultado = await lerResposta(resposta);

    if (!resposta.ok) {
      throw new Error(
        mensagemErro(resultado, 'Não foi possível cadastrar o pet.')
      );
    }

    nomePet.value = '';
    especiePet.value = '';

    // Atualiza a lista a partir dos dados persistidos no servidor.
    await carregarTutor();

    if (erro.value) {
      throw new Error(
        `Pet enviado, mas não foi possível atualizar a lista. ${erro.value}`
      );
    }

    sucesso.value = 'Pet cadastrado com sucesso!';
  } catch (e) {
    console.error('Erro ao cadastrar pet:', e);
    erro.value = e.message || 'Erro ao cadastrar pet.';
  } finally {
    salvandoPet.value = false;
  }
}

async function excluirTutor() {
  erro.value = '';
  sucesso.value = '';

  if (pets.value.length > 0) {
    erro.value =
      'Este tutor possui pets vinculados. Remova ou transfira os pets antes de excluí-lo.';
    return;
  }

  const confirmou = window.confirm(
    'Deseja realmente remover este tutor?'
  );

  if (!confirmou) {
    return;
  }

  excluindoTutor.value = true;

  try {
    const tutorId = obterTutorId();

    const resposta = await fetch(
      `${API_URL}/tutores/${encodeURIComponent(tutorId)}`,
      { method: 'DELETE' }
    );

    const resultado = await lerResposta(resposta);

    if (!resposta.ok) {
      throw new Error(
        mensagemErro(resultado, 'Não foi possível excluir o tutor.')
      );
    }

    await router.push('/tutores');
  } catch (e) {
    console.error('Erro ao excluir tutor:', e);
    erro.value = e.message || 'Erro ao excluir tutor.';
  } finally {
    excluindoTutor.value = false;
  }
}

watch(
  () => route.params.id,
  () => carregarTutor(),
  { immediate: true }
);
</script>

<template>
  <div>
    <header
      class="d-flex justify-content-between align-items-center flex-wrap gap-3 mb-4"
    >
      <div>
        <h1 class="h2 fw-bold">Detalhes do Tutor</h1>
        <p class="text-secondary mb-0">
          Informações e pets vinculados.
        </p>
      </div>

      <RouterLink to="/tutores" class="btn btn-outline-primary">
        ← Voltar
      </RouterLink>
    </header>

    <div v-if="erro" class="alert alert-danger" role="alert">
      {{ erro }}
    </div>

    <div v-if="sucesso" class="alert alert-success" role="status">
      {{ sucesso }}
    </div>

    <div v-if="carregando" class="alert alert-info">
      Carregando dados...
    </div>

    <template v-else-if="tutor">
      <section class="card mb-4">
        <div class="card-header fw-bold">
          Dados do tutor
        </div>

        <div class="card-body">
          <p>
            <strong>ID:</strong>
            {{ tutor.id }}
          </p>

          <p>
            <strong>Nome:</strong>
            {{ tutor.nome }}
          </p>

          <p class="mb-0">
            <strong>Telefone:</strong>
            {{ tutor.telefone || 'Não informado' }}
          </p>
        </div>
      </section>

      <section class="card mb-4">
        <div
          class="card-header fw-bold d-flex justify-content-between align-items-center"
        >
          <span>Pets vinculados</span>
          <span class="badge bg-primary">
            {{ pets.length }}
          </span>
        </div>

        <div class="card-body">
          <p
            v-if="pets.length === 0"
            class="text-secondary mb-0"
          >
            Nenhum pet vinculado a este tutor.
          </p>

          <div v-else class="table-responsive">
            <table class="table table-striped align-middle">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Nome</th>
                  <th>Espécie</th>
                  <th>Ações</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="pet in pets" :key="pet.id">
                  <td>{{ pet.id }}</td>
                  <td>{{ pet.nome }}</td>
                  <td>{{ pet.especie }}</td>
                  <td>
                    <RouterLink
                      :to="`/pets/${pet.id}`"
                      class="btn btn-sm btn-primary">
                      Detalhes
                    </RouterLink>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <section class="card mb-4">
        <div class="card-header fw-bold">
          Cadastrar pet para {{ tutor.nome }}
        </div>

        <div class="card-body">
          <form class="row g-3" @submit.prevent="cadastrarPet">
            <div class="col-md-6">
              <label for="nomePet" class="form-label">
                Nome do pet *
              </label>

              <input
                id="nomePet"
                v-model.trim="nomePet"
                type="text"
                class="form-control"
                placeholder="Ex.: Luna"
                required
                :disabled="salvandoPet"
              />
            </div>

            <div class="col-md-6">
              <label for="especiePet" class="form-label">
                Espécie *
              </label>

              <select
                id="especiePet"
                v-model="especiePet"
                class="form-select"
                required
                :disabled="salvandoPet"
              >
                <option value="" disabled>
                  Selecione a espécie
                </option>
                <option value="Cachorro">Cachorro</option>
                <option value="Gato">Gato</option>
                <option value="Coelho">Coelho</option>
                <option value="Tartaruga">Tartaruga</option>
                <option value="Ave">Ave</option>
                <option value="Outro">Outro</option>
              </select>
            </div>

            <div class="col-12">
              <button type="submit" class="btn btn-success" :disabled="!nomePet.trim() || !especiePet || salvandoPet ">
                {{ salvandoPet ? 'Salvando...': 'Cadastrar Pet'}}
              </button>
            </div>
          </form>
        </div>
      </section>

      <button
        type="button"
        class="btn btn-danger"
        :disabled="excluindoTutor"
        @click="excluirTutor"
      >
        {{
          excluindoTutor
            ? 'Excluindo...'
            : 'Excluir Tutor'
        }}
      </button>
    </template>
  </div>
</template>
